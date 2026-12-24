import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { federation } from '@module-federation/vite'

// Magpie额度监控（MagpieQuota）前端联邦配置。
// 参照 MoviePilot-Frontend v3 的 module-federation-guide.md 与上游示例插件编写：
//   1. 入口保持 dist/assets/remoteEntry.js，与 get_render_mode() 的产物目录一致；
//   2. vue / vuetify 由主应用提供，import: false 表示不重复打包；
//   3. 过滤 .v-* 与 .mdi-* 样式，避免覆盖主应用主题。
export default defineConfig({
  plugins: [
    vue(),
    federation({
      name: 'MagpieQuota',
      filename: 'assets/remoteEntry.js',
      exposes: {
        './Page': './src/components/Page.vue',
        './Config': './src/components/Config.vue',
      },
      dts: false,
      shared: {
        vue: {
          requiredVersion: false,
          import: false,
        },
        vuetify: {
          requiredVersion: false,
          import: false,
          singleton: true,
        },
        'vuetify/styles': {
          requiredVersion: false,
          import: false,
          singleton: true,
        },
      },
    }),
  ],
  build: {
    // 联邦依赖顶层 await，target 必须是 esnext
    target: 'esnext',
    minify: false,
    cssCodeSplit: true,
  },
  css: {
    preprocessorOptions: {
      scss: {
        additionalData: '/* 主应用已提供 Vuetify 样式 */',
      },
    },
    postcss: {
      plugins: [
        {
          postcssPlugin: 'internal:charset-removal',
          AtRule: {
            charset: atRule => {
              if (atRule.name === 'charset') atRule.remove()
            },
          },
        },
        {
          postcssPlugin: 'vuetify-filter',
          Root(root) {
            root.walkRules(rule => {
              if (rule.selector && (rule.selector.includes('.v-') || rule.selector.includes('.mdi-'))) {
                rule.remove()
              }
            })
          },
        },
      ],
    },
  },
  server: {
    port: 5001,
    cors: true,
    origin: 'http://localhost:5001',
  },
})
