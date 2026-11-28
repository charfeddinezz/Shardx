#!/usr/bin/env bash
# Full ShardBrowser Launcher development environment.
# Runs from postCreateCommand; safe to re-run.
set -euo pipefail

export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "==> System packages"
sudo apt-get update
sudo apt-get install -y \
  build-essential pkg-config libwebkit2gtk-4.1-dev libayatana-appindicator3-dev \
  librsvg2-dev libssl-dev patchelf \
  ripgrep fd-find fzf bat eza zoxide direnv tmux git-delta htop tree ncdu unzip \
  xdotool scrot

sudo ln -sf /usr/bin/fdfind /usr/local/bin/fd
sudo ln -sf /usr/bin/batcat /usr/local/bin/bat

echo "==> Rust"
if ! command -v cargo >/dev/null 2>&1; then
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs |
    sh -s -- -y --profile default
fi

echo "==> CLI tools"
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
if ! command -v starship >/dev/null 2>&1; then
  curl -sS https://starship.rs/install.sh | sh -s -- -y -b "$HOME/.local/bin"
fi
if ! command -v mise >/dev/null 2>&1; then
  curl https://mise.run | sh
fi
if ! command -v yq >/dev/null 2>&1; then
  YQ_TAG="$(curl -s https://api.github.com/repos/mikefarah/yq/releases/latest | jq -r '.tag_name')"
  curl -sL "https://github.com/mikefarah/yq/releases/download/${YQ_TAG}/yq_linux_amd64" \
    -o "$HOME/.local/bin/yq"
  chmod +x "$HOME/.local/bin/yq"
fi
if ! command -v lazygit >/dev/null 2>&1; then
  LG_TAG="$(curl -s https://api.github.com/repos/jesseduffield/lazygit/releases/latest |
    jq -r '.tag_name' | sed 's/^v//')"
  curl -sL "https://github.com/jesseduffield/lazygit/releases/download/v${LG_TAG}/lazygit_${LG_TAG}_Linux_x86_64.tar.gz" |
    tar xz -C /tmp lazygit
  mv /tmp/lazygit "$HOME/.local/bin/"
fi
if ! command -v ruff >/dev/null 2>&1; then
  "$HOME/.local/bin/uv" tool install ruff
fi
if command -v gh >/dev/null 2>&1; then
  gh extension install dlvhdr/gh-dash || true
fi

echo "==> Node dependencies"
cd "$ROOT"
npm ci --no-audit --no-fund
npm run build:ui-kit

echo "==> Playwright"
npx playwright install --with-deps chromium

echo "==> ShardBrowser Python SDK"
pip install --user shardx

echo "==> Shell integration"
for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
  [ -f "$rc" ] || continue
  if ! grep -q '>>> shardx dev tools >>>' "$rc"; then
    shell="bash"
    case "$rc" in *zshrc) shell="zsh" ;; esac
    cat >>"$rc" <<EOF

# >>> shardx dev tools >>>
export PATH="\$HOME/.cargo/bin:\$HOME/.local/bin:\$PATH"
[ -f /usr/share/doc/fzf/examples/key-bindings.$shell ] && . /usr/share/doc/fzf/examples/key-bindings.$shell
command -v starship >/dev/null && eval "\$(starship init $shell)"
command -v zoxide >/dev/null && eval "\$(zoxide init $shell)"
command -v direnv >/dev/null && eval "\$(direnv hook $shell)"
command -v mise >/dev/null && eval "\$(mise activate $shell)"
# <<< shardx dev tools <<<
EOF
  fi
done

echo "==> automation-bot (محلي بالكامل، بدون ذكاء خارجي)"
pip install --user -q fastapi uvicorn httpx pydantic python-dotenv
if ! command -v ollama >/dev/null 2>&1; then
  curl -fsSL https://ollama.com/install.sh | sh
fi
echo "للاستخدام: cd automation-bot && ./pull-model.sh qwen2.5:0.5b && ./run.sh (المنفذ 8765)"

echo "==> Done. Desktop: open the forwarded port 6080 and use password 'vscode'."
