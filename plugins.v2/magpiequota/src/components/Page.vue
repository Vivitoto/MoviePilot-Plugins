<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { errorText, formatAmount, formatPercent, formatTime, unwrapResponse } from '../utils'

// 宿主传入的实例标识与认证 API，插件分身同样可用。
const props = defineProps({
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: '' },
  sourcePluginId: { type: String, default: '' },
  nativeSubscribe: { type: Function, default: null },
})

const emit = defineEmits(['action', 'switch', 'close'])

const snapshot = ref({ accounts: [], error: null })
const loading = ref(false)
const refreshing = ref(false)

let ticker

const accounts = computed(() => snapshot.value.accounts || [])
const aggregate = computed(() => snapshot.value.aggregate || null)
const refreshSeconds = computed(() => Math.max(0, Number(snapshot.value.page_refresh_seconds) || 0))
const errorMessage = computed(() => errorText(snapshot.value.error))
const checkedAt = computed(() => formatTime(snapshot.value.checked_at))
const thresholdText = computed(() => {
  const threshold = snapshot.value.threshold || {}
  if (threshold.value === undefined || threshold.value === null) return ''
  return threshold.mode === 'absolute'
    ? `阈值剩余 ≤ ${threshold.value}`
    : `阈值剩余 ≤ ${threshold.value}%`
})
const totalGroups = computed(() => aggregate.value?.groups || [])

/** 汇总当前快照的账号、监控窗口与最低剩余，供顶部概览展示。 */
const summary = computed(() => {
  const all = accounts.value.flatMap(account => account.windows || [])
  const watched = all.filter(window => window.watched)
  const remaining = watched
    .map(window => window.remaining)
    .filter(value => typeof value === 'number' && Number.isFinite(value))
  const times = watched
    .flatMap(window => [window.resets_at, window.runs_out_at])
    .filter(Boolean)
    .sort()
  return {
    accountCount: accounts.value.length,
    watchedCount: watched.length,
    lowCount: watched.filter(window => window.low).length,
    lowest: remaining.length ? Math.min(...remaining) : null,
    nextReset: times[0] || null,
  }
})

/** 统计单个账号下处于监控范围的窗口数。 */
function countWatched(account) {
  return (account.windows || []).filter(window => window.watched).length
}

/** 统计单个账号下低于阈值的窗口数。 */
function countLow(account) {
  return (account.windows || []).filter(window => window.watched && window.low).length
}

/** 返回单个账号监控窗口里的最低剩余百分比。 */
function accountLowest(account) {
  const values = (account.windows || [])
    .filter(window => window.watched && typeof window.remaining === 'number' && Number.isFinite(window.remaining))
    .map(window => window.remaining)
  return values.length ? Math.min(...values) : null
}

// 账号默认折叠，点击标题展开明细
const expanded = ref({})

/** 切换单个账号的展开状态。 */
function toggleAccount(key) {
  expanded.value = { ...expanded.value, [key]: !expanded.value[key] }
}

/** 判断账号是否展开。 */
function isExpanded(key) {
  return Boolean(expanded.value[key])
}

/** 读取一次额度快照，供页面首次加载与定时轮询共用。 */
async function load() {
  if (loading.value) return
  loading.value = true
  try {
    const data = await props.api.get(`plugin/${props.pluginId}/status`)
    snapshot.value = unwrapResponse(data) || { accounts: [], error: null }
  } catch (err) {
    // 轮询失败时保留上一次成功读数，避免窗口整页清空后重建造成跳动
    snapshot.value = {
      ...(snapshot.value || {}),
      accounts: snapshot.value?.accounts || [],
      error: { type: '请求失败', status: err?.status || null },
    }
  } finally {
    loading.value = false
  }
}

/** 手动触发一次巡检，结果直接回填到页面。 */
async function refresh() {
  if (refreshing.value) return
  refreshing.value = true
  try {
    const data = await props.api.post(`plugin/${props.pluginId}/refresh`)
    const result = unwrapResponse(data)
    if (result) snapshot.value = result
    emit('action')
  } catch (err) {
    snapshot.value = {
      ...(snapshot.value || {}),
      accounts: snapshot.value?.accounts || [],
      error: { type: '请求失败', status: err?.status || null },
    }
  } finally {
    refreshing.value = false
  }
}

/** 按配置间隔启动轮询；间隔为 0 时不启动。 */
function startTicker(seconds) {
  stopTicker()
  if (!seconds || seconds <= 0) return
  ticker = window.setInterval(() => {
    // 页面不在前台时跳过，避免后台空转
    if (document.hidden) return
    void load()
  }, seconds * 1000)
}

/** 停止轮询，页面关闭时调用。 */
function stopTicker() {
  if (ticker) {
    window.clearInterval(ticker)
    ticker = undefined
  }
}

/** 额度窗口进度条样式：低于阈值时用错误色。 */
function barClass(item) {
  if (item.low) return 'is-low'
  return (item.remaining ?? 0) <= 50 ? 'is-warn' : ''
}

function balanceText(balance) {
  if (!balance) return ''
  if (balance.text) return balance.text
  if (balance.amount !== null && balance.amount !== undefined) {
    return `${balance.currency || ''}${formatAmount(balance.amount)}`
  }
  return ''
}

onMounted(async () => {
  await load()
  startTicker(refreshSeconds.value)
})

// 关闭详情弹窗时组件卸载，轮询立即停止
onBeforeUnmount(() => stopTicker())
</script>

<template>
  <div class="mq-page">
    <header class="mq-header">
      <div class="mq-header__identity">
        <div class="mq-header__icon"><VIcon icon="mdi-gauge" size="24" /></div>
        <div>
          <div class="mq-eyebrow">MAGPIE QUOTA</div>
          <h1>Magpie额度监控</h1>
          <p>{{ snapshot.gateway || '未配置网关' }}<span v-if="thresholdText"> · {{ thresholdText }}</span><span v-if="refreshSeconds"> · 每 {{ refreshSeconds }} 秒刷新</span> · 上次刷新 {{ checkedAt }}</p>
        </div>
      </div>
      <div class="mq-header__actions">
        <VChip v-if="summary.lowCount" size="small" color="error" variant="tonal" prepend-icon="mdi-alert-circle-outline">
          {{ summary.lowCount }} 项低于阈值
        </VChip>
        <VChip v-else size="small" variant="tonal" prepend-icon="mdi-check-circle-outline">额度正常</VChip>
        <VBtn class="mq-refresh-btn" size="small" variant="tonal" prepend-icon="mdi-refresh" :loading="refreshing" @click="refresh">立即巡检</VBtn>
        <VBtn size="small" variant="text" icon="mdi-cog-outline" aria-label="配置" @click="() => emit('switch')" />
        <VBtn size="small" variant="text" icon="mdi-close" aria-label="关闭" @click="() => emit('close')" />
      </div>
    </header>

    <div class="mq-topbar"><span v-if="loading" /></div>

    <VAlert v-if="errorMessage" type="error" variant="tonal" density="compact" :icon="false">
      读取额度失败：{{ errorMessage }}
    </VAlert>

    <section class="mq-metrics">
      <div class="mq-metric mq-metric--info">
        <div class="mq-metric__icon"><VIcon icon="mdi-account-multiple-outline" size="17" /></div>
        <div><span>账号</span><strong>{{ summary.accountCount }}</strong></div>
      </div>
      <div class="mq-metric mq-metric--primary">
        <div class="mq-metric__icon"><VIcon icon="mdi-gauge" size="17" /></div>
        <div><span>监控窗口</span><strong>{{ summary.watchedCount }}</strong></div>
      </div>
      <div class="mq-metric" :class="summary.lowCount ? 'mq-metric--error' : 'mq-metric--success'">
        <div class="mq-metric__icon"><VIcon :icon="summary.lowCount ? 'mdi-alert-circle-outline' : 'mdi-check-circle-outline'" size="17" /></div>
        <div><span>低于阈值</span><strong>{{ summary.lowCount }}</strong></div>
      </div>
      <div class="mq-metric mq-metric--warm">
        <div class="mq-metric__icon"><VIcon icon="mdi-battery-outline" size="17" /></div>
        <div><span>最低剩余</span><strong>{{ summary.lowest === null ? '—' : `${summary.lowest}%` }}</strong></div>
      </div>
    </section>

    <section v-if="totalGroups.length" class="mq-card mq-totals">
      <header v-if="totalGroups.length > 1">合计剩余</header>
      <div v-for="group in totalGroups" :key="group.unit" class="mq-total-row">
        <span class="mq-total-row__unit">{{ group.unit.slice(0, 12) }}</span>
        <div class="mq-bar" role="progressbar" :aria-valuenow="group.pct ?? 0" aria-valuemin="0" aria-valuemax="100">
          <span :class="group.low ? 'is-low' : (group.pct ?? 0) <= 50 ? 'is-warn' : ''" :style="{ width: `${Math.min(100, Math.max(0, group.pct ?? 0))}%` }" />
        </div>
        <span class="mq-total-row__amount">剩余 {{ formatAmount(group.remaining) }} / {{ formatAmount(group.limit) }}</span>
        <strong>{{ formatPercent(group.pct) }}</strong>
      </div>
    </section>

    <div v-if="!accounts.length && !loading" class="mq-empty">
      <VIcon icon="mdi-gauge-empty" size="30" />
      <span>没有读取到账号额度，请检查网关地址与 API Key。</span>
    </div>

    <section v-for="account in accounts" :key="account.key" class="mq-card" :class="{ 'is-expanded': isExpanded(account.key), 'has-low': countLow(account) }">
      <button type="button" class="mq-card__toggle" :aria-expanded="isExpanded(account.key)" @click="toggleAccount(account.key)">
        <div class="mq-card__identity">
          <span class="mq-card__chevron"><VIcon :icon="isExpanded(account.key) ? 'mdi-chevron-up' : 'mdi-chevron-down'" size="18" /></span>
          <strong>{{ account.display_name }}</strong>
          <VChip v-if="account.provider" size="x-small" variant="tonal">{{ account.provider }}</VChip>
          <VChip v-if="account.plan" size="x-small" variant="tonal">{{ account.plan }}</VChip>
          <VChip v-if="account.last" size="x-small" variant="tonal" color="primary">当前账号</VChip>
          <VChip v-if="!account.watched" size="x-small" variant="outlined">未监控</VChip>
          <VChip v-if="countLow(account)" size="x-small" color="error" variant="tonal">{{ countLow(account) }} 项低于阈值</VChip>
        </div>
        <div class="mq-card__meta">
          <span>{{ countWatched(account) }} / {{ account.windows.length }} 个窗口监控中</span>
          <span v-if="accountLowest(account) !== null">最低剩余 {{ accountLowest(account) }}%</span>
        </div>
      </button>

      <div v-show="isExpanded(account.key)" class="mq-windows">
        <div v-if="account.balance" class="mq-balance">余额 {{ balanceText(account.balance) }}</div>
        <template v-if="account.windows.length">
        <div v-for="window in account.windows" :key="window.name" class="mq-win" :class="{ 'is-low': window.low, 'is-warn': !window.low && (window.remaining ?? 100) <= 50 }">
          <div class="mq-win__top">
            <VIcon :icon="window.low ? 'mdi-alert-circle-outline' : 'mdi-battery-outline'" size="17" :color="window.low ? 'error' : undefined" />
            <span class="mq-win__name">{{ window.name }}</span>
            <VChip v-if="window.watched" size="x-small" variant="outlined">监控中</VChip>
            <VChip v-if="window.low" size="x-small" color="error">低于阈值</VChip>
            <div class="mq-win__values">
              <span v-if="window.limit !== null && window.limit !== undefined">{{ formatAmount(window.remaining_amount) }} / {{ formatAmount(window.limit) }}<small v-if="window.unit"> {{ window.unit }}</small></span>
              <span v-else>已用 {{ formatAmount(window.amount) }}</span>
              <strong>{{ formatPercent(window.remaining) }}</strong>
            </div>
          </div>
          <div class="mq-bar" role="progressbar" :aria-valuenow="window.remaining ?? 0" aria-valuemin="0" aria-valuemax="100">
            <span :class="barClass(window)" :style="{ width: `${Math.min(100, Math.max(0, window.remaining ?? 0))}%` }" />
          </div>
          <div v-if="window.resets_at || window.runs_out_at" class="mq-win__foot">
            <span v-if="window.resets_at">重置 {{ formatTime(window.resets_at) }}</span>
            <span v-if="window.runs_out_at">预计用尽 {{ formatTime(window.runs_out_at) }}</span>
          </div>
        </div>
        </template>
      </div>
    </section>
  </div>
</template>

<style scoped>
.mq-page {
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
  gap: 16px;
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
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.mq-topbar {
  height: 4px;
  border-radius: 999px;
  overflow: hidden;
}

.mq-topbar > span {
  display: block;
  height: 100%;
  width: 35%;
  border-radius: inherit;
  background: rgb(var(--mq-accent));
  animation: mq-slide 0.9s ease-in-out infinite;
}

@keyframes mq-slide {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(390%); }
}

.mq-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.mq-metric {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border: 1px solid var(--mq-line);
  border-radius: var(--mq-radius-surface);
  background: var(--mq-card);
}

.mq-metric__icon {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  flex: 0 0 34px;
  border-radius: var(--mq-radius-control);
  background: var(--mq-accent-soft);
  color: rgb(var(--mq-accent));
}

.mq-metric--success .mq-metric__icon { background: var(--mq-green-soft); color: rgb(var(--mq-green)); }
.mq-metric--error { border-color: rgba(var(--mq-red), 0.24); background: var(--mq-red-soft); }
.mq-metric--error .mq-metric__icon { background: rgba(var(--mq-red), 0.14); color: rgb(var(--mq-red)); }
.mq-metric--warm .mq-metric__icon { background: var(--mq-amber-soft); color: rgb(var(--mq-amber)); }

.mq-metric div:last-child {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.mq-metric span {
  color: var(--mq-muted);
  font-size: 0.72rem;
}

.mq-metric strong {
  font-size: 1.05rem;
  font-weight: 650;
}

.mq-empty {
  display: grid;
  justify-items: center;
  align-content: center;
  gap: 10px;
  min-height: 140px;
  color: var(--mq-muted);
  font-size: 0.84rem;
  border: 1px dashed var(--mq-line);
  border-radius: var(--mq-radius-surface);
  background: var(--mq-card);
}

.mq-totals {
  padding: 12px 14px;
}

.mq-totals > header {
  margin-bottom: 8px;
  color: var(--mq-muted);
  font-size: 0.75rem;
  font-weight: 600;
}

.mq-total-row {
  display: grid;
  grid-template-columns: 72px minmax(80px, 1fr) auto 48px;
  align-items: center;
  gap: 10px;
  min-height: 32px;
}

.mq-total-row__unit {
  overflow: hidden;
  color: var(--mq-muted);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-overflow: ellipsis;
  text-transform: uppercase;
  white-space: nowrap;
}

.mq-total-row__amount {
  font-size: 0.78rem;
  white-space: nowrap;
}

.mq-total-row > strong {
  font-size: 0.82rem;
  text-align: end;
}

.mq-balance {
  padding: 10px 12px 2px;
  color: var(--mq-muted);
  font-size: 0.82rem;
}

.mq-card {
  overflow: hidden;
  border: 1px solid var(--mq-line);
  border-radius: var(--mq-radius-surface);
  background: var(--mq-card);
  transition: border-color 0.16s ease, box-shadow 0.16s ease;
}

.mq-card.has-low {
  border-color: rgba(var(--mq-red), 0.28);
}

.mq-card.is-expanded {
  box-shadow: 0 4px 16px rgba(28, 28, 33, 0.05);
}

.mq-card__toggle {
  appearance: none;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  width: 100%;
  padding: 12px 16px;
  border: 0;
  color: inherit;
  background: var(--mq-card-2);
  font: inherit;
  text-align: start;
  cursor: pointer;
}

.mq-card__toggle:hover {
  background: var(--mq-pill);
}

.mq-card__toggle:focus-visible {
  outline: 2px solid rgb(var(--mq-accent));
  outline-offset: -2px;
}

.mq-card__identity {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.mq-card__chevron {
  display: grid;
  place-items: center;
  color: var(--mq-muted);
  transition: transform 0.16s ease;
}

.mq-card.is-expanded .mq-card__chevron {
  color: rgb(var(--mq-accent));
}

.mq-card__identity strong {
  font-size: 0.92rem;
}

.mq-card__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  color: var(--mq-muted);
  font-size: 0.75rem;
}

.mq-windows {
  border-top: 1px solid var(--mq-line-2);
}

.mq-win {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 8px 10px;
  padding: 10px 12px;
  border-radius: var(--mq-radius-control);
  background: var(--mq-card-2);
}

.mq-win:last-child {
  margin-bottom: 10px;
}

.mq-win.is-warn {
  background: var(--mq-amber-soft);
}

.mq-win.is-low {
  background: var(--mq-red-soft);
}

.mq-win__top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.mq-win__name {
  font-size: 0.86rem;
  font-weight: 500;
  overflow-wrap: anywhere;
}

.mq-win__values {
  display: flex;
  align-items: baseline;
  gap: 12px;
  margin-left: auto;
  font-size: 0.84rem;
}

.mq-win__values strong {
  font-size: 0.92rem;
}

.mq-win__values small {
  color: var(--mq-muted);
  font-size: 0.72rem;
}

.mq-bar {
  height: 6px;
  border-radius: 999px;
  overflow: hidden;
  background: var(--mq-line);
}

.mq-bar > span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: rgb(var(--mq-accent));
}

.mq-bar > span.is-warn { background: rgb(var(--mq-amber)); }
.mq-bar > span.is-low { background: rgb(var(--mq-red)); }

.mq-win__foot {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  color: var(--mq-muted);
  font-size: 0.72rem;
}

@media (max-width: 1100px) {
  .mq-metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}

@media (max-width: 600px) {
  .mq-page { padding: 10px; }
  .mq-win__values { margin-left: 0; width: 100%; justify-content: flex-start; flex-wrap: wrap; }
  .mq-total-row {
    grid-template-columns: auto minmax(60px, 1fr) auto;
    grid-template-areas:
      "unit bar pct"
      "amount amount amount";
    gap: 6px 8px;
    min-height: 0;
    padding: 6px 0;
  }

  .mq-total-row__unit { grid-area: unit; }
  .mq-total-row .mq-bar { grid-area: bar; }
  .mq-total-row > strong { grid-area: pct; text-align: end; }
  .mq-total-row__amount { grid-area: amount; }
}

/* 与 Magpie 一致的控件：8px 圆角、细描边、浅底 */
.mq-page :deep(.v-btn),
.mq-page :deep(.v-chip),
.mq-page :deep(.v-field) {
  border-radius: var(--mq-radius-control) !important;
}

.mq-page :deep(.v-btn.bg-primary) {
  background: rgb(var(--mq-accent)) !important;
  color: #fff !important;
}

.mq-page :deep(.v-btn--variant-tonal) {
  background: var(--mq-accent-soft) !important;
  color: rgb(var(--mq-accent)) !important;
}

.mq-page :deep(.v-btn.mq-refresh-btn) {
  background: rgb(var(--mq-accent)) !important;
  color: #fff !important;
}

.mq-page :deep(.v-chip.bg-primary) {
  background: var(--mq-accent-soft) !important;
  color: rgb(var(--mq-accent)) !important;
}

.mq-page :deep(.v-chip.bg-error) {
  background: var(--mq-red-soft) !important;
  color: rgb(var(--mq-red)) !important;
}

.mq-page :deep(.v-field) {
  background: var(--mq-card);
  border-color: var(--mq-line);
}

.mq-page :deep(.v-field--hovered) {
  background: var(--mq-card-2);
}

.mq-page :deep(.v-field__input) {
  min-height: 44px;
  padding-top: 10px !important;
  padding-bottom: 8px !important;
}

.mq-page :deep(.v-field__input .v-chip) {
  margin-top: 2px;
}

.mq-page :deep(.v-field__outline__start),
.mq-page :deep(.v-field__outline__end),
.mq-page :deep(.v-field__outline__notch::before),
.mq-page :deep(.v-field__outline__notch::after) {
  border-color: var(--mq-line) !important;
}

.mq-page :deep(.v-field--focused .v-field__outline__start),
.mq-page :deep(.v-field--focused .v-field__outline__end),
.mq-page :deep(.v-field--focused .v-field__outline__notch::before),
.mq-page :deep(.v-field--focused .v-field__outline__notch::after) {
  border-color: rgb(var(--mq-accent)) !important;
}

.mq-page :deep(.v-switch__track.bg-primary) {
  background: rgb(var(--mq-accent)) !important;
  opacity: 1 !important;
}

.mq-page :deep(.v-switch__thumb.bg-primary) {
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
