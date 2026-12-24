// 本地开发挂载入口；正式运行时由 MoviePilot 通过联邦加载 Page / Config。
import { createApp } from 'vue'
import Page from './components/Page.vue'

createApp(Page, { pluginId: 'MagpieQuota' }).mount('#app')
