<script setup>
import { computed, onMounted, ref, resolveComponent } from 'vue'
import { errorText, unwrapResponse } from '../utils'

const props = defineProps({
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: '' },
  sourcePluginId: { type: String, default: '' },
  nativeSubscribe: { type: Function, default: null },
})

const emit = defineEmits(['save', 'close', 'switch'])

/** 表单默认值，与后端 get_form 返回的配置模型保持一致。 */
const DEFAULTS = {
  enabled: false,
  base_url: 'http://127.0.0.1:3425',
  api_key: '',
  api_key_set: false,
  cron: '*/30 * * * *',
  account_mode: 'active',
  selected_accounts: [],
  monitor_windows: [],
  threshold_mode: 'percent',
  threshold: 20,
  notify: true,
  notify_recover: false,
  notify_error: false,
  notify_once: true,
  cooldown_minutes: 60,
  page_refresh_seconds: 15,
}

const config = ref({ ...DEFAULTS, ...(props.initialConfig || {}) })
const probe = ref({ accounts: [], windows: [], error: null })
const probing = ref(false)
const testing = ref(false)
const testResult = ref(null)

const accountOptions = computed(() =>
  (probe.value.accounts || []).map(account => ({
    title: `${account.display_name}${account.provider ? ` · ${account.provider}` : ''}${account.last ? '（当前账号）' : ''}`,
    value: account.display_name,
  })),
)
const windowOptions = computed(() => probe.value.windows || [])
const probeError = computed(() => errorText(probe.value.error))

/** MP 宿主注册了 VCronField（可视化 cron 编辑器）；旧版宿主回退到普通输入框。 */
const cronField = computed(() =>
  resolveComponent('VCronField') !== 'VCronField' ? 'VCronField' : 'VTextField',
)

/** 后端只接受字符串列表，这里把逗号分隔的手工输入也整理成列表。 */
function normalizeList(value) {
  if (typeof value === 'string') {
    return value
      .split(/[,，]/)
      .map(item => item.trim())
      .filter(Boolean)
  }
  if (!Array.isArray(value)) return []
  return value.map(item => String(item).trim()).filter(Boolean)
}

/** 把表单里的数字字段转成数字，非法输入回到默认值。 */
function toNumber(value, fallback) {
  const number = Number(value)
  return Number.isFinite(number) ? number : fallback
}

/** 探测账号与窗口，刷新下拉选项。 */
async function loadWindows() {
  if (probing.value) return
  probing.value = true
  try {
    const data = await props.api.post(`plugin/${props.pluginId}/windows`, {
      base_url: String(config.value.base_url || '').trim(),
      api_key: String(config.value.api_key || '').trim(),
    })
    probe.value = unwrapResponse(data) || { accounts: [], windows: [], error: null }
  } catch (err) {
    probe.value = { accounts: [], windows: [], error: { type: '请求失败', status: err?.status || null } }
  } finally {
    probing.value = false
  }
}

/** 测试连接，直接使用当前表单里的配置，后端只回传账号与窗口数量。 */
async function testConnection() {
  if (testing.value) return
  testing.value = true
  testResult.value = null
  try {
    const data = unwrapResponse(await props.api.post(`plugin/${props.pluginId}/test`, {
      base_url: String(config.value.base_url || '').trim(),
      api_key: String(config.value.api_key || '').trim(),
    }))
    testResult.value = data?.success
      ? { ok: true, message: `连接成功：${data.accounts} 个账号，${data.windows} 个窗口` }
      : { ok: false, message: `连接失败：${errorText(data?.error) || '未知错误'}` }
  } catch (err) {
    testResult.value = { ok: false, message: `请求失败（HTTP ${err?.status || '未知'}）` }
  } finally {
    testing.value = false
  }
}

/** 保存配置，交给宿主写回插件配置。 */
function saveConfig() {
  emit('save', {
    enabled: Boolean(config.value.enabled),
    base_url: String(config.value.base_url || '').trim(),
    api_key: String(config.value.api_key || '').trim(),
    cron: String(config.value.cron || '').trim(),
    account_mode: config.value.account_mode || 'active',
    selected_accounts: normalizeList(config.value.selected_accounts),
    monitor_windows: normalizeList(config.value.monitor_windows),
    threshold_mode: config.value.threshold_mode || 'percent',
    threshold: toNumber(config.value.threshold, DEFAULTS.threshold),
    notify: Boolean(config.value.notify),
    notify_recover: Boolean(config.value.notify_recover),
    notify_error: Boolean(config.value.notify_error),
    notify_once: Boolean(config.value.notify_once),
    cooldown_minutes: Math.max(0, Math.trunc(toNumber(config.value.cooldown_minutes, DEFAULTS.cooldown_minutes))),
    page_refresh_seconds: Math.max(0, Math.trunc(toNumber(config.value.page_refresh_seconds, DEFAULTS.page_refresh_seconds))),
  })
}

onMounted(() => {
  // 打开配置页时顺手探测一次账号与窗口，失败不影响表单填写
  void loadWindows()
})
</script>

<template>
  <div class="mq-config">
    <header class="mq-header">
      <div class="mq-header__identity">
        <div class="mq-header__icon"><VIcon icon="mdi-gauge" size="22" /></div>
        <div>
          <div class="mq-eyebrow">MAGPIE QUOTA</div>
          <h1>Magpie额度监控</h1>
          <p>配置网关地址、监控范围与告警规则。</p>
        </div>
      </div>
      <div class="mq-header__actions">
        <VBtn size="small" variant="tonal" prepend-icon="mdi-lan-connect" :loading="testing" @click="testConnection">测试连接</VBtn>
        <VBtn size="small" variant="text" icon="mdi-close" aria-label="关闭" @click="() => emit('close')" />
      </div>
    </header>

    <VAlert v-if="testResult" :type="testResult.ok ? 'success' : 'error'" variant="tonal" density="compact" :icon="false">
      {{ testResult.message }}
    </VAlert>

    <section class="mq-panel">
      <div class="mq-panel__head">
        <div>
          <div class="mq-panel__kicker">GATEWAY</div>
          <h2>网关</h2>
        </div>
        <VSwitch v-model="config.enabled" label="启用插件" color="primary" density="compact" hide-details />
      </div>
      <div class="mq-panel__body">
        <VRow>
          <VCol cols="12">
            <VTextField v-model="config.base_url" label="网关地址" placeholder="http://127.0.0.1:3425" density="compact" hide-details variant="outlined" />
          </VCol>
          <VCol cols="12" md="6">
            <VTextField v-model="config.api_key" label="API Key" type="password" autocomplete="new-password" density="compact" hide-details placeholder="留空表示不修改" variant="outlined" />
          </VCol>
          <VCol cols="12" md="6">
            <component :is="cronField" v-model="config.cron" label="巡检 cron" placeholder="*/30 * * * *" density="compact" hide-details variant="outlined" />
          </VCol>
        </VRow>
        <div class="mq-panel__hint">
          在 Magpie 管理页「网关 → 网关密钥」创建并复制密钥填入这里。{{ config.api_key_set ? '已经保存过密钥，留空表示继续使用原密钥。' : '留空将无法读取额度。' }}
        </div>
      </div>
    </section>

    <section class="mq-panel">
      <div class="mq-panel__head">
        <div>
          <div class="mq-panel__kicker">SCOPE</div>
          <h2>监控范围</h2>
        </div>
      </div>
      <div class="mq-panel__body">
        <VRow>
          <VCol cols="12" md="4">
            <VSelect
              v-model="config.account_mode"
              :items="[
                { title: '仅当前账号', value: 'active' },
                { title: '全部账号', value: 'all' },
                { title: '指定账号', value: 'selected' },
              ]"
              label="账号范围"
              density="compact"
              hide-details
              variant="outlined"
            />
          </VCol>
          <VCol cols="12" md="8">
            <VCombobox
              v-model="config.selected_accounts"
              :items="accountOptions"
              item-title="title"
              item-value="value"
              label="指定账号（指定模式生效）"
              multiple
              chips
              closable-chips
              density="compact"
              hide-details
              :disabled="config.account_mode !== 'selected'"
              variant="outlined"
            />
          </VCol>
          <VCol cols="12">
            <VCombobox
              v-model="config.monitor_windows"
              :items="windowOptions"
              label="监控窗口（留空自动选择）"
              multiple
              chips
              closable-chips
              density="compact"
              hide-details
              variant="outlined"
            />
          </VCol>
        </VRow>
        <div class="mq-panel__hint mq-panel__hint--row">
          <span>留空时按 Total credits → Extra credits → 首个非辅助窗口自动选择。</span>
          <VBtn size="x-small" variant="text" prepend-icon="mdi-magnify" :loading="probing" @click="loadWindows">探测账号与窗口</VBtn>
          <span v-if="probeError" class="mq-panel__error">探测失败：{{ probeError }}</span>
          <span v-else-if="probe.accounts?.length">已探测 {{ probe.accounts.length }} 个账号 / {{ probe.windows.length }} 个窗口</span>
        </div>
      </div>
    </section>

    <section class="mq-panel">
      <div class="mq-panel__head">
        <div>
          <div class="mq-panel__kicker">ALERT</div>
          <h2>阈值与通知</h2>
        </div>
      </div>
      <div class="mq-panel__body">
        <VRow>
          <VCol cols="12" sm="6" md="3">
            <VSelect
              v-model="config.threshold_mode"
              :items="[
                { title: '剩余百分比', value: 'percent' },
                { title: '剩余绝对值', value: 'absolute' },
              ]"
              label="阈值口径"
              density="compact"
              hide-details
              variant="outlined"
            />
          </VCol>
          <VCol cols="12" sm="6" md="3">
            <VTextField v-model="config.threshold" label="阈值" type="number" density="compact" hide-details variant="outlined" />
          </VCol>
          <VCol cols="12" sm="6" md="3">
            <VTextField v-model="config.cooldown_minutes" label="重复提醒间隔（分钟）" type="number" density="compact" hide-details variant="outlined" />
          </VCol>
          <VCol cols="12" sm="6" md="3">
            <VTextField v-model="config.page_refresh_seconds" label="详情页刷新（秒，0 关闭）" type="number" density="compact" hide-details variant="outlined" />
          </VCol>
        </VRow>
        <div class="mq-switches">
          <VSwitch v-model="config.notify_once" label="只提醒一次" color="primary" hide-details />
          <VSwitch v-model="config.notify" label="低额度时通知" color="primary" hide-details />
          <VSwitch v-model="config.notify_recover" label="额度恢复后通知" color="primary" hide-details />
          <VSwitch v-model="config.notify_error" label="接口异常时通知" color="primary" hide-details />
        </div>
      </div>
    </section>

    <footer class="mq-actions">
      <span class="mq-actions__hint">测试与探测使用当前表单里的网关地址和密钥，不会改动已保存配置</span>
      <div class="mq-actions__right">
        <VBtn size="small" variant="text" @click="() => emit('switch')">查看详情</VBtn>
        <VBtn size="small" variant="text" @click="() => emit('close')">关闭</VBtn>
        <VBtn size="small" color="primary" @click="saveConfig">保存配置</VBtn>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.mq-config {
    /* 浅色：对齐 Magpie 自身浅色主题 */
  --mq-accent: 79, 70, 229;
  --mq-green: 24, 154, 88;
  --mq-red: 193, 50, 50;
  --mq-amber: 180, 83, 9;
  --mq-accent-soft: rgba(var(--mq-accent), 0.12);
  --mq-green-soft: rgba(var(--mq-green), 0.12);
  --mq-red-soft: rgba(var(--mq-red), 0.12);
  --mq-amber-soft: rgba(var(--mq-amber), 0.12);
  /* 基础表面跟随 MP 主题，浅色下与 Magpie 的 #f4f4f6/#fff 基本一致 */
  --mq-bg: rgb(var(--v-theme-background));
  --mq-card: rgb(var(--v-theme-surface));
  --mq-card-2: rgba(var(--v-theme-on-surface), 0.035);
  --mq-pill: rgba(var(--v-theme-on-surface), 0.06);
  --mq-line: rgba(var(--v-border-color), 0.45);
  --mq-line-2: rgba(var(--v-border-color), 0.16);
  --mq-fg: rgb(var(--v-theme-on-surface));
  --mq-muted: rgba(var(--v-theme-on-surface), 0.62);
  --mq-radius-control: 8px;
  --mq-radius-surface: 12px;
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 18px;
  color: var(--mq-fg);
  background: var(--mq-bg);
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", system-ui, sans-serif;
}

.mq-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.mq-header__identity {
  display: flex;
  align-items: center;
  gap: 12px;
}

.mq-header__icon {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  flex: 0 0 40px;
  border-radius: var(--mq-radius-control);
  color: rgb(var(--mq-accent));
  background: var(--mq-accent-soft);
}

.mq-eyebrow {
  color: rgb(var(--mq-accent));
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.mq-header h1 {
  margin: 2px 0 3px;
  font-size: 1.22rem;
  font-weight: 600;
  line-height: 1.25;
}

.mq-header p {
  margin: 0;
  color: var(--mq-muted);
  font-size: 0.8rem;
}

.mq-header__actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mq-panel {
  overflow: hidden;
  border: 1px solid var(--mq-line);
  border-radius: var(--mq-radius-surface);
  background: var(--mq-card);
}

.mq-panel__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  min-height: 54px;
  padding: 10px 18px;
  border-bottom: 1px solid var(--mq-line-2);
  background: var(--mq-card-2);
}

.mq-panel__head :deep(.v-switch) {
  margin: 0;
}

.mq-panel__kicker {
  color: rgb(var(--mq-accent));
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.mq-panel__head h2 {
  margin: 2px 0 0;
  font-size: 0.95rem;
  font-weight: 600;
}

.mq-panel__body {
  padding: 18px;
}

.mq-panel :deep(.v-row) {
  margin: -10px;
}

.mq-panel :deep(.v-col) {
  padding: 10px;
}

.mq-panel__hint {
  margin-top: 14px;
  color: var(--mq-muted);
  font-size: 0.76rem;
  line-height: 1.6;
}

.mq-panel__hint--row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  padding-top: 14px;
  border-top: 1px solid var(--mq-line-2);
}

.mq-panel__error {
  color: var(--mq-red);
}

.mq-switches {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  align-items: center;
  gap: 10px 16px;
  margin-top: 18px;
  padding-top: 14px;
  border-top: 1px solid var(--mq-line-2);
}

.mq-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 18px;
  border: 1px solid var(--mq-line);
  border-radius: var(--mq-radius-surface);
  background: var(--mq-card);
}

.mq-actions__hint {
  color: var(--mq-muted);
  font-size: 0.75rem;
}

.mq-actions__right {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-left: auto;
}

@media (max-width: 600px) {
  .mq-config { padding: 10px; }
  .mq-panel__body { padding: 14px; }
  .mq-actions__right { margin-left: 0; width: 100%; justify-content: flex-end; }
}

/* 与 Magpie 一致的控件：8px 圆角、细描边、浅底 */
.mq-config :deep(.v-btn),
.mq-config :deep(.v-chip),
.mq-config :deep(.v-field) {
  border-radius: var(--mq-radius-control) !important;
}

.mq-config :deep(.v-btn.bg-primary) {
  background: rgb(var(--mq-accent)) !important;
  color: #fff !important;
}

.mq-config :deep(.v-btn--variant-tonal) {
  background: var(--mq-accent-soft) !important;
  color: rgb(var(--mq-accent)) !important;
}

.mq-config :deep(.v-btn.mq-refresh-btn) {
  background: rgb(var(--mq-accent)) !important;
  color: #fff !important;
}

.mq-config :deep(.v-chip.bg-primary) {
  background: var(--mq-accent-soft) !important;
  color: rgb(var(--mq-accent)) !important;
}

.mq-config :deep(.v-chip.bg-error) {
  background: var(--mq-red-soft) !important;
  color: rgb(var(--mq-red)) !important;
}

.mq-config :deep(.v-field) {
  background: var(--mq-card);
  border-color: var(--mq-line);
}

.mq-config :deep(.v-field--hovered) {
  background: var(--mq-card-2);
}

.mq-config :deep(.v-field__input) {
  min-height: 44px;
  padding-top: 10px !important;
  padding-bottom: 8px !important;
}

.mq-config :deep(.v-field__input .v-chip) {
  margin-top: 2px;
}

.mq-config :deep(.v-field__outline__start),
.mq-config :deep(.v-field__outline__end),
.mq-config :deep(.v-field__outline__notch::before),
.mq-config :deep(.v-field__outline__notch::after) {
  border-color: var(--mq-line) !important;
}

.mq-config :deep(.v-field--focused .v-field__outline__start),
.mq-config :deep(.v-field--focused .v-field__outline__end),
.mq-config :deep(.v-field--focused .v-field__outline__notch::before),
.mq-config :deep(.v-field--focused .v-field__outline__notch::after) {
  border-color: rgb(var(--mq-accent)) !important;
}

.mq-config :deep(.v-switch__track.bg-primary) {
  background: rgb(var(--mq-accent)) !important;
  opacity: 1 !important;
}

.mq-config :deep(.v-switch__thumb.bg-primary) {
  background: #fff !important;
  color: #fff !important;
}
/* MP 深色模式：基础表面已由 Vuetify 变量自动适配，这里提亮强调色 */
.v-theme--dark .mq-page,
.v-theme--dark .mq-config {
  --mq-card-2: rgba(var(--v-theme-on-surface), 0.04);
  --mq-pill: rgba(var(--v-theme-on-surface), 0.07);
  --mq-line-2: rgba(var(--v-border-color), 0.16);
  --mq-accent: 167, 139, 250;
  --mq-green: 111, 217, 155;
  --mq-red: 242, 139, 130;
  --mq-amber: 242, 181, 68;
  --mq-accent-soft: rgba(var(--mq-accent), 0.16);
  --mq-green-soft: rgba(var(--mq-green), 0.16);
  --mq-red-soft: rgba(var(--mq-red), 0.16);
  --mq-amber-soft: rgba(var(--mq-amber), 0.16);
}
/* 移动端：按钮靠右成行、指标卡紧凑、输入框 16px 防 iOS 聚焦缩放 */
@media (max-width: 600px) {
  .mq-page,
  .mq-config {
    padding: 10px;
    gap: 14px;
  }

  .mq-header__actions {
    width: 100%;
    justify-content: flex-end;
  }

  .mq-header h1 {
    font-size: 1.1rem;
  }

  .mq-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }

  .mq-metric {
    padding: 10px;
    gap: 8px;
  }

  .mq-metric__icon {
    width: 30px;
    height: 30px;
    flex: 0 0 30px;
  }

  .mq-metric strong {
    font-size: 0.96rem;
  }

  .mq-card__toggle {
    padding: 10px 12px;
  }

  .mq-win {
    margin: 8px;
    padding: 10px;
  }

  .mq-panel__head {
    padding: 10px 14px;
  }

  .mq-panel__body {
    padding: 14px;
  }

  .mq-switches {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .mq-actions {
    padding: 10px 14px;
  }

  .mq-actions__right {
    margin-left: 0;
    width: 100%;
    justify-content: flex-end;
  }

  .mq-page :deep(.v-field__input),
  .mq-config :deep(.v-field__input) {
    font-size: 16px;
  }
}
</style>

/* 与 Magpie 一致的控件：8px 圆角、细描边、浅底 */
.mq-config :deep(.v-btn),
.mq-config :deep(.v-chip),
.mq-config :deep(.v-field) {
  border-radius: var(--mq-radius-control) !important;
}

.mq-config :deep(.v-btn.bg-primary) {
  background: rgb(var(--mq-accent)) !important;
  color: #fff !important;
}

.mq-config :deep(.v-btn--variant-tonal) {
  background: var(--mq-accent-soft) !important;
  color: rgb(var(--mq-accent)) !important;
}

.mq-config :deep(.v-btn.mq-refresh-btn) {
  background: rgb(var(--mq-accent)) !important;
  color: #fff !important;
}

.mq-config :deep(.v-chip.bg-primary) {
  background: var(--mq-accent-soft) !important;
  color: rgb(var(--mq-accent)) !important;
}

.mq-config :deep(.v-chip.bg-error) {
  background: var(--mq-red-soft) !important;
  color: rgb(var(--mq-red)) !important;
}

.mq-config :deep(.v-field) {
  background: var(--mq-card);
  border-color: var(--mq-line);
}

.mq-config :deep(.v-field--hovered) {
  background: var(--mq-card-2);
}

.mq-config :deep(.v-field__input) {
  min-height: 38px;
}

.mq-config :deep(.v-field__outline__start),
.mq-config :deep(.v-field__outline__end),
.mq-config :deep(.v-field__outline__notch::before),
.mq-config :deep(.v-field__outline__notch::after) {
  border-color: var(--mq-line);
}

.mq-config :deep(.v-field--focused .v-field__outline__start),
.mq-config :deep(.v-field--focused .v-field__outline__end),
.mq-config :deep(.v-field--focused .v-field__outline__notch::before),
.mq-config :deep(.v-field--focused .v-field__outline__notch::after) {
  border-color: rgb(var(--mq-accent)) !important;
}

.mq-config :deep(.v-switch__track.bg-primary) {
  background: rgb(var(--mq-accent)) !important;
  opacity: 1 !important;
}

.mq-config :deep(.v-switch__thumb.bg-primary) {
  background: #fff !important;
  color: #fff !important;
}
