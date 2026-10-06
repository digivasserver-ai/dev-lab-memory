# Termux Connector Patch Proposal

## Overview
This document proposes a way to add Acode-like connector functionality (FTP/SFTP, WebDAV, Git, cloud storage) to Termux through a set of enhancements that work within Termux's existing architecture, without requiring modification of Termux core.

## Core Concept
Instead of attempting to modify Termux itself (which would create maintenance overhead), create a "Connector Add-on" for Termux consisting of:
1. A unified command-line interface for remote operations
2. Pre-configured helper tools using existing robust backends (primarily rclone for storage, git for source code)
3. Integration scripts for seamless use with Termux's editor and shell
4. Optional automation integration with dev lab's existing systems

## Why This Approach?
- **Termux Limitations**: True filesystem mounting in Termux is challenging due to Android's security model and lack of default CAP_SYS_ADMIN for FUSE
- **Existing Tools**: Termux already can install excellent tools like rclone, lftp, git, etc.
- **User Experience**: Provide Acode-like convenience via command line (e.g., `tedit remote:file.txt`) rather than requiring GUI
- **Maintainability**: Works as an add-on; updates don't require Termux fork synchronization
- **Dev Lab Fit**: Aligns with existing automation and scripting culture

## Proposed Implementation

### 1. Backend Selection: Hybrid Approach (rclone + git)
- **Why rclone**: Supports 50+ storage types including FTP, SFTP, WebDAV, Google Drive, Dropbox, S3, etc. - ideal for file storage/services
- **Why git**: Essential for source code hosting (GitHub, GitLab, Bitbucket, etc.) - Termux already includes excellent git toolchain
- **Termux Availability**: `pkg install rclone git` works reliably
- **No Mounting Required**: Can use rclone/git command-line operations which work perfectly in Termux without FUSE
- **Backend Selection Logic**:
  - **File/Storage Services**: Use rclone (Google Drive, Dropbox, OneDrive, Box, FTP, SFTP, WebDAV, S3, etc.)
  - **Source Code Repositories**: Use git (GitHub, GitLab, Bitbucket, Azure Repos, etc.)
  - **Special Cases**: Some services may have specialized tools (e.g., for email storage like Gmail - though not ideal for general file storage, tools like `gmailfs` or IMAP-based solutions exist)

### 2. Core Components
The patch would consist of:

#### A. Installation Script (`termux-connector-install`)
- Checks/ installs dependencies: rclone, lftp, git, etc.
- Creates default configuration templates
- Installs helper scripts to `$PREFIX/bin/`
- Adds smart aliases and completions
- Optional: Sets up automatic credential helper integration

#### B. Helper Scripts (installed to `$PREFIX/bin/`)

| Command | Purpose | Example Usage |
|---------|---------|---------------|
| `tls` | List remote directory | `tls gdrive:Documents/` |
| `tcat` | View remote file | `tcat dropbox:notes.txt` |
| `tedit` | Edit remote file (download→edit→upload) | `tedit ftp://server.com/file.py` |
| `tcp` | Copy to remote | `tcp local.txt gdrive:backup/` |
| `tmv` | Move/rename remote | `tmv old.txt gdrive:archive/` |
| `trm` | Remove remote file | `trm s3:bucket/logs/old.log` |
| `tmir` | Mirror/sync directory | `tmir ./project gdrive:projects/` |
| `tgit` | Git operations on remote repo | `tgit github:user/repo status`<br>`tgit gitlab:user/repo status`<br>`tgit bitbucket:user/repo pull` |
| `tconf` | Configure/manage remotes | `tconf add gdrive` |
| `tstatus` | Show connector status/mounts | `tstatus` |

#### C. Key Helper Script Logic (Examples)

##### tedit - Edit a remote file (download→edit→upload)
```bash
#!/bin/bash
# tedit - Edit a remote file using $EDITOR
# Usage: tedit <remote_path>
# Incorporates signal-36 retry patterns from dev lab sync scripts

REMOTE="$1"
if [ -z "$REMOTE" ]; then
  echo "Usage: tedit <remote_path>"
  echo "Example: tedit gdrive:Documents/notes.txt"
  exit 1
fi

# Create temporary file with cleanup trap
TMPFILE=$(mktemp)
TIMESTAMP_FILE="${TMPFILE}.timestamp"
trap "rm -f $TMPFILE $TIMESTAMP_FILE" EXIT

# Download remote file to temp with retry (signal-36 safety)
_download_with_retry() {
  local _tries=3
  for _i in $(seq 1 $_tries); do
    if rclone copyto "$REMOTE" "$TMPFILE"; then
      return 0
    fi
    if [ "$_i" -lt $_tries ]; then
      sleep 5
    fi
  done
  return 1
}

# Upload local file to remote with retry (signal-36 safety)
_upload_with_retry() {
  local _tries=3
  for _i in $(seq 1 $_tries); do
    if rclone copyto "$TMPFILE" "$REMOTE"; then
      return 0
    fi
    if [ "$_i" -lt $_tries ]; then
      sleep 5
    fi
  done
  return 1
}

# Download remote file
if ! _download_with_retry; then
  echo "Failed to download $REMOTE"
  exit 1
fi

# Open in editor
${EDITOR:-vi} "$TMPFILE"

# If file was modified, upload back
if [ "$TMPFILE" -nt "$TIMESTAMP_FILE" 2>/dev/null ] || [ ! -f "$TIMESTAMP_FILE" ]; then
  touch -t "$(date +%Y%m%d%H%M.%S)" "$TIMESTAMP_FILE"
  if ! _upload_with_retry; then
    echo "Failed to upload changes to $REMOTE"
    echo "Your changes are saved in $TMPFILE"
    exit 1
  fi
  echo "Changes uploaded to $REMOTE"
fi
```

##### tgit - Git operations on remote repo
```bash
#!/bin/bash
# tgit - Git operations on remote repositories
# Usage: tgit <remote> <command> [args]
# Examples: tgit github:user/repo status, tgit gitlab:user/repo pull
# Incorporates signal-36 retry patterns from dev lab sync scripts

REMOTE="$1"
shift
if [ -z "$REMOTE" ] || [ $# -eq 0 ]; then
  echo "Usage: tgit <remote> <command> [args]"
  echo "Example: tgit github:user/repo status"
  exit 1
fi

# Git operation with retry (signal-36 safety)
_git_with_retry() {
  local _tries=3
  for _i in $(seq 1 $_tries); do
    if git "$@"; then
      return 0
    fi
    if [ "$_i" -lt $_tries ]; then
      sleep 2
    fi
  done
  return 1
}

if ! _git_with_retry "$REMOTE" "$@"; then
  echo "Git operation failed: git $REMOTE $*"
  exit 1
fi
```

#### D. Configuration System
- **rclone Remotes**: Uses rclone's native config (`~/.config/rclone/rclone.conf`)
  - Provides `tconf` script for easy remote setup:
    ```
    tconf add gdrive   # Interactive setup for Google Drive
    tconf add dropbox  # Interactive setup for Dropbox
    tconf add ftp      # Interactive setup for FTP
    tconf add webdav   # Interactive setup for WebDAV (Nextcloud/ownCloud)
    ```
- **Git Repositories**: Configured via standard git tools:
  - SSH keys: `ssh-keygen` + `ssh-copy-id` or manual setup in `~/.ssh/`
  - Personal Access Tokens: `git config --global credential.helper store` or use `.netrc`
  - The `tgit` command works with any git remote accessible via standard git configuration
- Could include dev lab-specific presets (e.g., for lab's own servers) in `presets/` directory

### 3. Integration with Dev Lab Systems
The connector patch could enhance existing dev lab automation:

#### A. Storage Map Enhancement
Modify `/root/map_storage.sh` to:
- Detect configured rclone remotes
- Add remote storage usage to STORAGE_MAP.md
- Example addition to storage map:
  ```
  ## Remote Storage (via rclone)
  - gdrive: 12.3G/15.0G (82%)
  - dropbox: 1.2G/2.0G (60%)
  - ftp://lab-server: 4.5G/10.0G (45%)
  ```

#### B. Master Map Enhancement
Add connector status to `/root/MASTER_MAP.md`:
```
## 6. Connector Status
- rclone remotes: 3 (gdrive, dropbox, ftp)
- git remotes: 2 (github, gitlab) 
- Last sync: 2026-10-06T18:30:00+0000
- Available protocols: FTP, SFTP, WebDAV, S3 (via rclone)
- Available services: Google Drive, Dropbox, OneDrive, Box, GitHub, GitLab, Bitbucket, etc.
```

#### C. Automation Hooks
- Add connector verification to `devlab_init.sh` checks
- Create `connector_sync.sh` for periodic remote synchronization
- Enhance `relay_watch.sh` to trigger connector operations on session changes

### 4. Installation & Usage Flow
1. User runs: `curl -sSL https://example.com/termux-connector-install.sh | bash`
2. Script installs dependencies (rclone, git, lftp, etc.) and helper scripts
3. For file storage services: User runs `tconf add gdrive` (follows prompts to authorize)
4. For git repositories: User ensures git is configured (SSH keys or PATs set up)
5. User can now:
   - Edit remote file: `tedit gdrive:project/main.py`
   - List GitHub repo: `tls github:user/repo/` 
   - Check GitLab repo status: `tgit gitlab:user/repo status`
   - Clone a bitbucket repo: `tgit bitbucket:user/repo clone`
6. Optional: Add `source $PREFIX/etc/termux-connector-aliases` to `.bashrc`/`zshrc`

### 5. Advantages Over Alternatives
| Approach | Pros | Cons |
|----------|------|------|
| **This Proposal** | - No Termux fork needed<br>- Uses proven tools (rclone, git)<br>- Works in stock Termux<br>- Easy to update/remove<br>- Fits dev lab scripting culture | - CLI-only (no GUI)<br>- Requires learning command names<br>- No automatic mounting |
| Fork Termux + Add GUI Connectors | - True Acode-like experience<br>- GUI integration | - High maintenance<br>- Android GUI complexity<br>- Diverges from upstream Termux |
| FUSE Mounting Approach | - Transparent access<br>- Works with any tool | - FUSE difficult in Termux<br>- Permission issues<br>- Performance overhead<br>- Unreliable on non-rooted devices |
| Individual Tool Installation | - Simple to start<br>- No extra layers | - Fragmented experience<br>- No unified interface<br>- Manual configuration each time |

### 6. Risks & Mitigations
| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| rclone configuration complexity | Medium | Medium | Provide `tconf` with guided presets; include examples in README |
| Command name conflicts | Low | Low | Use `t` prefix (tsync, tcopy, etc.); allow disabling aliases |
| Credential security | Medium | High | Advise use of encrypted storage; integrate with Android Keystore if possible; never log credentials |
| Dependency bloat | Low | Low | Only install what's actually used; allow minimal install option |
| Android API changes | Low | Medium | rclone and core tools are stable; test with updates |

### 7. Relation to Existing Dev Lab Work
This proposal complements and enhances:
- **Storage Mapping**: Adds remote storage visibility to maps
- **Memory Layer**: Provides tools to edit remote memory files directly
- **Automation**: Could trigger connector syncs during dev lab routines
- **Playbook**: Would become a new verified implementation once tested

### 8. Next Steps for Implementation
1. **Create prototype scripts** in `/root/termux-connectors/`
2. **Test with common remotes** (Google Drive, Dropbox, FTP test server)
3. **Document installation and usage**
4. **Add verification steps** to dev lab checks
5. **Consider including in BUILD_PLAN_ACODE_TERMUX_IDE.md** as a potential feature

## Files to Create
- `/root/termux-connectors/install.sh` - Main installer
- `/root/termux-connectors/bin/tedit` - Edit remote file helper
- `/root/termux-connectors/bin/tls` - List remote helper
- `/root/termux-connectors/bin/tconf` - Remote configuration helper (rclone)
- `/root/termux-connectors/bin/tgit` - Git operations helper
- `/root/termux-connectors/README.md` - Usage documentation
- `/root/termux-connectors/presets/` - Pre-configured remote templates

## Verification in Dev Lab
Once implemented, verification could include:
- Successful installation and configuration of at least one storage remote (e.g., Google Drive via rclone)
- Successful git remote operations (e.g., GitHub/GitLab repo access via tgit)
- Ability to view/edit/sync a remote file via the helper commands (tedit, tcat, etc.)
- Appearance of remote storage in STORAGE_MAP.md (both rclone and git remotes)
- Connector status reporting in MASTER_MAP.md (separate counts for rclone and git remotes)
- No increase in devlab_init.sh runtime or failure rate

## Conclusion
This Termux Connector Patch proposal provides a practical, maintainable way to bring Acode-like connector functionality to Termux. By leveraging existing tools (rclone for file storage, git for source code) and creating a unified CLI interface with signal-36 safety patterns modeled after dev lab's own sync scripts, it enhances Termux's usability for remote work while staying true to its command-line nature and avoiding the complexities of GUI integration or filesystem modification in Android's constrained environment.

The solution covers:
- **File Storage Services**: Google Drive, Dropbox, OneDrive, Box, FTP, SFTP, WebDAV, S3, and 40+ more via rclone
- **Source Code Repositories**: GitHub, GitLab, Bitbucket, Azure Repos, and any git remote via standard git tools
- **Specialized Services**: Options for email storage and other niche services through specialized tools