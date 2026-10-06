# Build Plan Notes: Integrated Acode+Termux Mobile IDE

## Overview
This document contains notes related to the build plan for an integrated Android application that combines Acode's code editing capabilities with Termux's Linux terminal environment.

## Source
- Generated in response to user request: "write up a build plan for this concept"
- Conversation session: ses_eed84e5efffeBJA2C33sbynI7s
- Date: Tue Oct 06 2026

## Key Points from Build Plan

### Project Name
DevLab Mobile IDE

### Core Concept
Single Android app combining:
- Acode-inspired code editor (syntax highlighting, themes, file management)
- Termux-inspired terminal/Linux environment (PRoot-based, package management)
- Unified connector subsystem (FTP/SFTP, WebDAV, Git, cloud storage)

### Technical Architecture
- Editor Pane: Based on RSyntaxTextArea or similar
- Terminal Pane: Embedded terminal emulator (jackpal/Android-Terminal-Emulator)
- Shared Services: File system, connector API, process environment, event bus
- Linux Userspace: PRoot environment with package repository

### Development Roadmap (6-month MVP)
1. Preparation (2 weeks): Repo setup, spike prototypes
2. Foundation (4 weeks): Embedded terminal + basic editor co-existence
3. Editor Enhancement (5 weeks): Syntax highlighting, themes, editing features
4. Terminal Enhancement (4 weeks): Shell, keyboard extras, package management
5. Connector Subsystem (6 weeks): Unified API for FTP/SFTP, WebDAV, Git, cloud
6. Integration & Polish (4 weeks): Bidirectional sync, UI refinements
7. Testing & Release (2 weeks): Dogfooding, bug fixing, release prep

### Key Dependencies
- Terminal: jackpal/Android-Terminal-Emulator (Apache 2.0)
- Syntax Highlighting: RSyntaxTextArea (LGPL 3.0) or alternative
- SSH/SFTP: sshj (MIT)
- FTP/FTPS: Apache Commons Net (Apache 2.0)
- WebDAV: jackrabbit-webdav (Apache 2.0)
- Git: JGit (EPL-2.0)
- Cloud: Google Drive API, Dropbox SDK (various permissive licenses)

### Risks & Mitigations
- Performance lag: Profile aggressively, start minimal
- Scoped Storage: Use app-private storage, Storage Access Framework
- Connector complexity: Implement one connector fully before adding others
- License conflicts: Clean-room implementation, avoid code copying
- User expectation: Market as integrated IDE, not general Termux replacement

### Success Metrics (MVP)
- Open/edit/sync files in both panes
- Run shell commands in terminal
- Use at least one connector (e.g., SFTP) for remote file editing
- <2% crash rate in dogfooding
- App launch <2 seconds on mid-range device
- Published on GitHub Releases with 100+ downloads first month

## Related Links in Memory
- Playbook entry: See PLAYBOOK.md (Integrated Mobile IDE Concept section)
- Toolchain verification: See Kotlin/JVM toolchain section in PLAYBOOK.md
- Development resources: Check /root/android-sdk/, /root/dev-lab-memory/

## Next Steps
1. Fork/create Android Studio project
2. Add terminal emulator dependency and get shell running
3. Add editor component and get basic syntax highlighting
4. Create shared workspace and wire open/save between views
5. Begin phase-by-phase implementation per roadmap
