say "after: keeper=$("$PREFIX/pgrep" -cf 'devlab_keepalive[.]sh' 2>/dev/null) guard=$("$PREFIX/pgrep" -cf 'devlab_keeper_guard[.]sh' 2>/dev/null)"
# --- "where am I" on every wake-up (owner directive 2026-12-02) ---
# Runs Termux-side on purpose: only this layer sees the real /proc, the real
# clock, toolbox exec and the battery. The proot bind-mounts fakes for all four.
if [ -x "$HOME_DIR/devlab_orient.sh" ]; then
  sh "$HOME_DIR/devlab_orient.sh" >/dev/null 2>&1
  say "orient: $(tail -1 "$HOME_DIR/devlab_orient.log" 2>/dev/null | tr -d '\n')"
else
  say "orient: script MISSING at ~/devlab_orient.sh"
fi
say "boot ensure done"