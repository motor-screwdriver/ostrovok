// Сайт документации «О!дин шаг». Только docs (без блога), страницы в content/, корень сайта — «Что это и зачем».
const config = {
  title: 'О!дин шаг',
  tagline: 'Агентная система характеристик отелей',
  url: 'http://localhost:8081',
  baseUrl: '/',
  favicon: 'img/favicon.svg',
  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  i18n: {defaultLocale: 'ru', locales: ['ru']},
  markdown: {format: 'detect', mermaid: true, hooks: {onBrokenMarkdownLinks: 'throw'}},
  themes: ['@docusaurus/theme-mermaid'],
  presets: [
    [
      'classic',
      {
        docs: {path: 'content', routeBasePath: '/', sidebarPath: './sidebars.mjs'},
        blog: false,
        theme: {customCss: './src/css/custom.css'},
      },
    ],
  ],
  themeConfig: {
    navbar: {
      title: 'О!дин шаг',
      items: [
        {to: '/how-it-works/architecture', label: 'Как это работает', position: 'left'},
        {to: '/features', label: 'Признаки', position: 'left'},
        {to: '/api', label: 'API', position: 'left'},
        {href: 'http://localhost:8000/docs', label: 'Swagger', position: 'right'},
      ],
    },
    footer: {style: 'light', copyright: 'О!дин шаг — агентная система характеристик отелей. Регион: Барселона.'},
    colorMode: {respectPrefersColorScheme: true},
    mermaid: {theme: {light: 'neutral', dark: 'dark'}},
    tableOfContents: {maxHeadingLevel: 3},
  },
};

export default config;
