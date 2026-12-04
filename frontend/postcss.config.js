import tailwindcss from '@tailwindcss/postcss'

const theme = `
@theme {
  --font-sans: "Inter", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --color-paper: #f6f7f9;
  --color-card: #ffffff;
  --color-ink: #101828;
  --color-muted: #667085;
  --color-rule: #e4e7ec;
  --color-accent: #1849a9;
  --color-accent-dark: #123a87;
  --color-alert: #b42318;
  --color-ok: #067647;
  --color-warn: #b54708;
}
`

const detectiveTheme = {
  postcssPlugin: 'detective-theme',
  Once(root, { parse }) {
    if (root.source?.input?.file?.replace(/\\/g, '/').endsWith('src/detective.css')) {
      root.append(parse(theme))
    }
  },
}

export default {
  plugins: [detectiveTheme, tailwindcss()],
}