import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import { fileURLToPath } from 'node:url';

export default defineConfig({
  site: 'https://lchserver.com',
  srcDir: fileURLToPath(new URL('./site/', import.meta.url)),
  outDir: fileURLToPath(new URL('./docs/artifact/portfolio-frame/build/', import.meta.url)),
  cacheDir: fileURLToPath(new URL('./docs/artifact/portfolio-frame/cache/', import.meta.url)),
  output: 'static',
  trailingSlash: 'always',
  devToolbar: { enabled: false },
  // Explicit routes keep the application in the repository's existing site directory.
  integrations: [{
    name: 'portfolio-routes',
    hooks: {
      'astro:config:setup': ({ injectRoute }) => {
        injectRoute({ pattern: '/', entrypoint: fileURLToPath(new URL('./site/Home.astro', import.meta.url)) });
        injectRoute({ pattern: '/projects/[slug]/', entrypoint: fileURLToPath(new URL('./site/ProjectDetail.astro', import.meta.url)) });
        injectRoute({ pattern: '/404', entrypoint: fileURLToPath(new URL('./site/NotFound.astro', import.meta.url)) });
      },
    },
  }],
  vite: { plugins: [tailwindcss()] },
});
