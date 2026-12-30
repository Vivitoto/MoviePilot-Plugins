import { a as _export_sfc, b as __mf_2, c as __mf_8, t as numberValue, u as metric, v as runtime, w as trendSegments, x as shortTime, d as __mf_16, y as __mf_15, e as __mf_19, f as __mf_17, g as __mf_11, i as __mf_12, o as __mf_6, j as __mf_14, k as __mf_20, l as __mf_13, p as __mf_9, q as __mf_10, z as __mf_3, m as __mf_7, n as __mf_18, r as __mf_4, A as __mf_5, B as formatTime, s as errorText } from './_plugin-vue_export-helper-BUDaL1PN.js';

const _hoisted_1 = ["aria-busy"];
const _hoisted_2 = { class: "vs-shell" };
const _hoisted_3 = { class: "vs-head" };
const _hoisted_4 = { class: "vs-head-title" };
const _hoisted_5 = { class: "d-flex align-center flex-wrap ga-3" };
const _hoisted_6 = { class: "text-h5" };
const _hoisted_7 = { class: "vs-actions" };
const _hoisted_8 = { class: "vs-scroll" };
const _hoisted_9 = { class: "vs-overview" };
const _hoisted_10 = { class: "vs-hero-copy" };
const _hoisted_11 = {
  class: "vs-hero-icon",
  "aria-hidden": "true"
};
const _hoisted_12 = { class: "vs-hero-text" };
const _hoisted_13 = { class: "vs-hero-title text-h4 my-1" };
const _hoisted_14 = { class: "text-caption text-medium-emphasis" };
const _hoisted_15 = {
  key: 0,
  class: "text-caption text-medium-emphasis mt-2"
};
const _hoisted_16 = {
  key: 1,
  class: "text-caption text-medium-emphasis mt-2"
};
const _hoisted_17 = { class: "vs-battery text-center" };
const _hoisted_18 = { class: "text-h5" };
const _hoisted_19 = { class: "vs-card-title text-subtitle-2 mb-1" };
const _hoisted_20 = {
  class: "vs-metrics",
  "aria-label": "实时指标"
};
const _hoisted_21 = { class: "d-flex align-center ga-1 text-medium-emphasis" };
const _hoisted_22 = { class: "text-caption" };
const _hoisted_23 = { class: "text-h6" };
const _hoisted_24 = { class: "text-caption ml-1" };
const _hoisted_25 = { class: "d-flex align-center justify-space-between ga-2 mb-1" };
const _hoisted_26 = { class: "vs-card-title text-subtitle-2" };
const _hoisted_27 = { class: "text-caption text-medium-emphasis" };
const _hoisted_28 = {
  key: 0,
  class: "vs-empty text-caption text-medium-emphasis py-3"
};
const _hoisted_29 = { class: "d-flex align-center justify-space-between flex-wrap ga-1" };
const _hoisted_30 = { class: "text-body-2" };
const _hoisted_31 = { class: "text-caption text-medium-emphasis" };
const _hoisted_32 = { class: "text-caption text-medium-emphasis" };
const _hoisted_33 = { class: "d-flex align-center justify-space-between flex-wrap ga-2 mb-3" };
const _hoisted_34 = { class: "vs-card-title text-subtitle-2" };
const _hoisted_35 = { class: "text-caption text-medium-emphasis" };
const _hoisted_36 = ["aria-label"];
const _hoisted_37 = ["points"];
const _hoisted_38 = ["points"];
const _hoisted_39 = ["cx", "cy"];
const _hoisted_40 = ["x1", "x2"];
const _hoisted_41 = ["cx", "cy"];
const _hoisted_42 = { class: "text-caption text-medium-emphasis" };
const _hoisted_43 = {
  key: 1,
  class: "vs-empty text-caption text-medium-emphasis py-4"
};
const _hoisted_44 = { class: "d-flex align-center justify-space-between flex-wrap ga-2 text-caption text-medium-emphasis" };
const _hoisted_45 = { class: "d-flex flex-wrap ga-3" };
const _hoisted_46 = {
  class: "vs-legend-line",
  viewBox: "0 0 22 6",
  "aria-hidden": "true"
};
const _hoisted_47 = ["stroke-dasharray"];
const _hoisted_48 = { class: "vs-chart-note" };
const _hoisted_49 = { class: "text-caption text-medium-emphasis" };


const _sfc_main = {
  __name: 'Page',
  props: {
  api: { type: Object, default: () => ({}) }, pluginId: { type: String, default: 'VoltSentry' },
  sourcePluginId: { type: String, default: '' }, nativeSubscribe: { type: Function, default: null },
},
  emits: ['action', 'switch', 'close'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;
const snapshot = __mf_2(null);
const samples = __mf_2([]);
const loading = __mf_2(false);
const error = __mf_2('');
let timer;
let disposed = false;
let interval = 15;
const state = __mf_8(() => snapshot.value?.state);
const latest = __mf_8(() => snapshot.value?.latest || {});
const monitor = __mf_8(() => snapshot.value?.monitor || {});
const target = __mf_8(() => monitor.value.host ? `${monitor.value.host}:${monitor.value.port ?? 3493}` : '--');
const status = __mf_8(() => {
  if (!state.value) return { label: '尚未采样', tone: 'muted' }
  if (!state.value.connected || monitor.value.connected === false) return { label: '离线', tone: 'muted' }
  return {
    online: { label: '市电正常', tone: 'info' },
    on_battery: { label: '电池供电', tone: 'warning' },
    low_battery: { label: '低电量', tone: 'critical' },
  }[state.value.status?.state] || { label: '状态未知', tone: 'muted' }
});
const charge = __mf_8(() => state.value?.connected && monitor.value.connected !== false ? numberValue(latest.value.battery_charge) : null);
const statusColor = __mf_8(() => ({ info: 'success', warning: 'warning', critical: 'error', muted: 'default' }[status.value.tone]));
const events = __mf_8(() => (snapshot.value?.events || []).slice(0, 6));
const cards = __mf_8(() => {
  const list = [
    ['负载', metric(latest.value.load_percent), '%', 'mdi-gauge'],
    ['输入电压', metric(latest.value.input_voltage), 'V', 'mdi-transmission-tower'],
    ['输出电压', metric(latest.value.output_voltage), 'V', 'mdi-power-plug-outline'],
    ['电池电压', metric(latest.value.battery_voltage), 'V', 'mdi-battery-charging-outline'],
    ['输出频率', metric(latest.value.output_frequency), 'Hz', 'mdi-sine-wave'],
  ];
  const runtimeText = runtime(state.value?.vars?.['battery.runtime']);
  if (runtimeText !== '--') list.push(['剩余续航', runtimeText, '', 'mdi-timer-sand']);
  return list
});
const LEGACY_SAMPLE_FIELDS = {
  'battery.charge': 'battery_charge', 'battery.voltage': 'battery_voltage', 'input.voltage': 'input_voltage',
  'output.voltage': 'output_voltage', 'output.frequency': 'output_frequency', 'ups.load': 'load_percent',
};
const CHART_DEFINITIONS = {
  'battery.charge': { label: '电池电量', unit: '%', min: 0, max: 100 },
  'ups.load': { label: '负载', unit: '%', min: 0, max: 100 },
  'input.voltage': { label: '输入电压', unit: 'V', min: 160, max: 260 },
  'output.voltage': { label: '输出电压', unit: 'V', min: 160, max: 260 },
  'battery.voltage': { label: '电池电压', unit: 'V', min: 9, max: 15 },
  'output.frequency': { label: '输出频率', unit: 'Hz', min: 45, max: 55 },
  'input.frequency': { label: '输入频率', unit: 'Hz', min: 45, max: 55 },
  'input.voltage.fault': { label: '故障输入电压', unit: 'V', min: 160, max: 260 },
  'battery.runtime': { label: '剩余续航', unit: 's', min: 0 },
  'battery.current': { label: '电池电流', unit: 'A' },
  'output.current': { label: '输出电流', unit: 'A' },
  'ups.temperature': { label: 'UPS 温度', unit: '°C' },
  'ups.realpower': { label: '实际功率', unit: 'W' },
};
const SERIES_STYLES = [
  { tone: 's1', dash: '' },
  { tone: 's2', dash: '7 4' },
  { tone: 's3', dash: '2 4' },
  { tone: 's4', dash: '9 3 2 3' },
  { tone: 's5', dash: '12 4' },
  { tone: 's6', dash: '4 3 1 3' },
  { tone: 's7', dash: '3 3' },
  { tone: 's8', dash: '14 2 2 2' },
];
const DEFAULT_CHART_KEYS = ['battery.charge', 'ups.load'];
const chartSamples = __mf_8(() => samples.value.map(sample => {
  const values = { ...(sample.values || {}) };
  for (const [key, field] of Object.entries(LEGACY_SAMPLE_FIELDS)) {
    if (values[key] === undefined) {
      const number = numberValue(sample[field]);
      if (number !== null) values[key] = number;
    }
  }
  return { created_at: sample.created_at, connected: sample.connected, values }
}));
function chartUnit(key) {
  if (key.endsWith('.voltage')) return 'V'
  if (key.endsWith('.frequency')) return 'Hz'
  if (key.endsWith('.runtime')) return 's'
  if (key.endsWith('.temperature')) return '°C'
  if (key.endsWith('.current')) return 'A'
  if (key.endsWith('.realpower')) return 'W'
  if (key.endsWith('.charge') || key.endsWith('.load')) return '%'
  return ''
}
function resolveMetric(key) {
  const known = CHART_DEFINITIONS[key] || {};
  const numbers = chartSamples.value.map(sample => sample.values[key]).filter(value => Number.isFinite(value));
  let min = known.min;
  let max = known.max;
  if (min === undefined || max === undefined) {
    const low = numbers.length ? Math.min(...numbers) : 0;
    const high = numbers.length ? Math.max(...numbers) : 100;
    const padding = (high - low) * 0.1 || Math.abs(high || 1) * 0.1 || 1;
    min = low - padding;
    max = high + padding;
  }
  return { key, min, max, label: known.label || key, unit: known.unit !== undefined ? known.unit : chartUnit(key) }
}
const selectedKeys = __mf_8(() => {
  const configured = snapshot.value?.chart_metrics;
  return Array.isArray(configured) && configured.length ? configured : DEFAULT_CHART_KEYS
});
const selectedMetrics = __mf_8(() => selectedKeys.value.map((key, index) => ({
  ...resolveMetric(key),
  tone: SERIES_STYLES[index % SERIES_STYLES.length].tone,
  dash: SERIES_STYLES[index % SERIES_STYLES.length].dash,
})));
const series = __mf_8(() => selectedMetrics.value.map(item => ({
  ...item, lines: trendSegments(chartSamples.value, item.key, item.min, item.max),
})));
const chartEmpty = __mf_8(() => !series.value.some(item => item.lines.length));

const hoverIndex = __mf_2(null);
const chartRange = __mf_8(() => {
  const times = samples.value.map(sample => new Date(sample.created_at).getTime()).filter(Number.isFinite);
  if (!times.length) return null
  const start = Math.min(...times);
  const end = Math.max(...times);
  return { start, duration: (end - start) || 1 }
});
function chartX(time) {
  const range = chartRange.value;
  return range ? 40 + ((time - range.start) / range.duration) * 920 : 0
}
const hoverPoint = __mf_8(() => {
  if (hoverIndex.value === null) return null
  const sample = chartSamples.value[hoverIndex.value];
  if (!sample) return null
  const time = new Date(sample.created_at).getTime();
  if (!Number.isFinite(time)) return null
  const x = chartX(time);
  const markers = [];
  const values = [];
  for (const item of selectedMetrics.value) {
    const value = numberValue(sample.values?.[item.key]);
    if (value === null) continue
    const ratio = ((value - item.min) / (item.max - item.min || 1)) * 100;
    markers.push({ key: item.key, tone: item.tone, y: 180 - Math.min(100, Math.max(0, ratio)) * 1.5 });
    const text = item.key.endsWith('.runtime') ? runtime(value) : metric(value, item.unit);
    values.push({ key: item.key, label: item.label, tone: item.tone, text });
  }
  return { x, left: Math.min(90, Math.max(10, x / 10)), time: shortTime(sample.created_at), markers, values }
});
function onChartMove(event) {
  const svg = event.currentTarget.querySelector('svg');
  if (!svg) return
  const rect = svg.getBoundingClientRect();
  if (!rect.width) return
  const x = 40 + ((event.clientX - rect.left) / rect.width) * 960;
  let best = null;
  let bestDistance = Infinity;
  samples.value.forEach((sample, index) => {
    const time = new Date(sample.created_at).getTime();
    if (!Number.isFinite(time)) return
    const distance = Math.abs(chartX(time) - x);
    if (distance < bestDistance) { best = index; bestDistance = distance; }
  });
  hoverIndex.value = best;
}
function clearChartHover() { hoverIndex.value = null; }

function area(points) {
  const coordinates = points.split(' ');
  return `${coordinates[0].split(',')[0]},200 ${points} ${coordinates.at(-1).split(',')[0]},200`
}

function setTicker(seconds) {
  clearInterval(timer);
  const number = Number(seconds);
  interval = Number.isFinite(number) ? Math.min(600, Math.max(0, number)) : 15;
  if (!disposed && interval > 0) timer = setInterval(load, interval * 1000);
}

async function load() {
  if (disposed || loading.value || document.hidden) return
  loading.value = true;
  try {
    const [next, history] = await Promise.all([
      props.api.get(`plugin/${props.pluginId}/status`),
      props.api.get(`plugin/${props.pluginId}/samples?limit=120`),
    ]);
    if (disposed) return
    if (!next?.monitor || !Array.isArray(history?.samples)) throw new Error('Invalid response')
    snapshot.value = next;
    samples.value = history.samples;
    error.value = '';
    if (next.page_refresh_seconds !== interval) setTicker(next.page_refresh_seconds);
  } catch (failure) {
    if (!disposed) error.value = errorText(failure);
  } finally {
    loading.value = false;
  }
}

__mf_16(() => { setTicker(15); void load(); });
__mf_15(() => { disposed = true; clearInterval(timer); });

return (_ctx, _cache) => {
  const _component_VChip = __mf_19("VChip");
  const _component_VBtn = __mf_19("VBtn");
  const _component_VAlert = __mf_19("VAlert");
  const _component_VIcon = __mf_19("VIcon");
  const _component_VProgressCircular = __mf_19("VProgressCircular");
  const _component_VSheet = __mf_19("VSheet");
  const _component_VTable = __mf_19("VTable");
  const _component_VListItem = __mf_19("VListItem");
  const _component_VList = __mf_19("VList");

  return (__mf_17(), __mf_11("section", {
    class: "vs-page",
    "aria-busy": loading.value
  }, [
    __mf_12("div", _hoisted_2, [
      __mf_12("header", _hoisted_3, [
        __mf_12("div", _hoisted_4, [
          _cache[2] || (_cache[2] = __mf_12("div", { class: "vs-kicker" }, "UPS MONITOR", -1)),
          __mf_12("div", _hoisted_5, [
            __mf_12("h1", _hoisted_6, __mf_6(monitor.value.display_name || monitor.value.name || 'UPS'), 1),
            __mf_14(_component_VChip, {
              class: "vs-status",
              size: "small",
              variant: "tonal",
              color: statusColor.value,
              role: "status"
            }, {
              default: __mf_20(() => [
                __mf_13(__mf_6(status.value.label), 1)
              ]),
              _: 1
            }, 8, ["color"])
          ])
        ]),
        __mf_12("div", _hoisted_7, [
          __mf_14(_component_VBtn, {
            color: "primary",
            variant: "tonal",
            icon: "mdi-refresh",
            size: "small",
            loading: loading.value,
            "aria-label": "刷新 UPS 状态",
            onClick: load
          }, null, 8, ["loading"]),
          __mf_14(_component_VBtn, {
            color: "primary",
            variant: "tonal",
            "prepend-icon": "mdi-cog-outline",
            size: "small",
            onClick: _cache[0] || (_cache[0] = $event => (emit('switch')))
          }, {
            default: __mf_20(() => [...(_cache[3] || (_cache[3] = [
              __mf_13("配置", -1)
            ]))]),
            _: 1
          }),
          __mf_14(_component_VBtn, {
            color: "error",
            variant: "flat",
            icon: "mdi-close",
            size: "small",
            "aria-label": "关闭",
            onClick: _cache[1] || (_cache[1] = $event => (emit('close')))
          })
        ])
      ]),
      __mf_12("div", _hoisted_8, [
        (error.value)
          ? (__mf_17(), __mf_9(_component_VAlert, {
              key: 0,
              type: "error",
              variant: "tonal",
              density: "compact",
              role: "alert"
            }, {
              default: __mf_20(() => [
                __mf_13(__mf_6(error.value), 1)
              ]),
              _: 1
            }))
          : __mf_10("", true),
        __mf_12("div", _hoisted_9, [
          __mf_14(_component_VSheet, { class: "vs-card vs-hero pa-4" }, {
            default: __mf_20(() => [
              __mf_12("div", _hoisted_10, [
                __mf_12("div", _hoisted_11, [
                  __mf_14(_component_VIcon, {
                    icon: "mdi-power-plug-outline",
                    size: "30"
                  })
                ]),
                __mf_12("div", _hoisted_12, [
                  _cache[4] || (_cache[4] = __mf_12("p", { class: "text-caption text-medium-emphasis" }, "电源状态", -1)),
                  __mf_12("h2", _hoisted_13, __mf_6(status.value.label), 1),
                  __mf_12("p", _hoisted_14, __mf_6(target.value) + " / " + __mf_6(monitor.value.name || '--') + " · " + __mf_6(__mf_3(shortTime)(snapshot.value?.checked_at)), 1),
                  (snapshot.value && !monitor.value.name)
                    ? (__mf_17(), __mf_11("p", _hoisted_15, "未配置 UPS 标识"))
                    : __mf_10("", true),
                  (snapshot.value && !state.value)
                    ? (__mf_17(), __mf_11("p", _hoisted_16, "请前往配置页填写 NUT 地址，启用插件后等待首次采样。"))
                    : __mf_10("", true)
                ])
              ]),
              __mf_12("div", _hoisted_17, [
                __mf_14(_component_VProgressCircular, {
                  class: "vs-ring",
                  "model-value": charge.value ?? 0,
                  size: 132,
                  width: 12,
                  color: "primary",
                  "aria-label": `电池电量 ${charge.value === null ? '未知' : Math.round(charge.value) + '%'}`
                }, {
                  default: __mf_20(() => [
                    __mf_12("span", _hoisted_18, __mf_6(charge.value === null ? '--' : Math.round(charge.value) + '%'), 1)
                  ]),
                  _: 1
                }, 8, ["model-value", "aria-label"]),
                _cache[5] || (_cache[5] = __mf_12("div", { class: "text-caption text-medium-emphasis mt-2" }, "电池电量", -1))
              ])
            ]),
            _: 1
          }),
          __mf_14(_component_VSheet, { class: "vs-card vs-conn pa-3" }, {
            default: __mf_20(() => [
              __mf_12("h2", _hoisted_19, [
                __mf_14(_component_VIcon, {
                  icon: "mdi-lan-connect",
                  size: "20",
                  class: "mr-1",
                  "aria-hidden": "true"
                }),
                _cache[6] || (_cache[6] = __mf_13("连接", -1))
              ]),
              __mf_14(_component_VTable, {
                density: "compact",
                class: "vs-kv"
              }, {
                default: __mf_20(() => [
                  __mf_12("tbody", null, [
                    __mf_12("tr", null, [
                      _cache[7] || (_cache[7] = __mf_12("th", { scope: "row" }, "NUT", -1)),
                      __mf_12("td", null, __mf_6(target.value), 1)
                    ]),
                    __mf_12("tr", null, [
                      _cache[8] || (_cache[8] = __mf_12("th", { scope: "row" }, "UPS", -1)),
                      __mf_12("td", null, __mf_6(monitor.value.name || '--'), 1)
                    ]),
                    __mf_12("tr", null, [
                      _cache[9] || (_cache[9] = __mf_12("th", { scope: "row" }, "驱动", -1)),
                      __mf_12("td", null, __mf_6(state.value?.vars?.['driver.version'] || '--'), 1)
                    ]),
                    __mf_12("tr", null, [
                      _cache[10] || (_cache[10] = __mf_12("th", { scope: "row" }, "更新", -1)),
                      __mf_12("td", null, __mf_6(__mf_3(shortTime)(snapshot.value?.checked_at)), 1)
                    ])
                  ])
                ]),
                _: 1
              })
            ]),
            _: 1
          }),
          __mf_12("div", _hoisted_20, [
            (__mf_17(true), __mf_11(__mf_7, null, __mf_18(cards.value, ([label, value, unit, icon]) => {
              return (__mf_17(), __mf_9(_component_VSheet, {
                key: label,
                class: "vs-card vs-metric pa-3"
              }, {
                default: __mf_20(() => [
                  __mf_12("div", _hoisted_21, [
                    __mf_14(_component_VIcon, {
                      icon: icon,
                      size: "20",
                      "aria-hidden": "true"
                    }, null, 8, ["icon"]),
                    __mf_12("span", _hoisted_22, __mf_6(label), 1)
                  ]),
                  __mf_12("strong", _hoisted_23, [
                    __mf_13(__mf_6(value), 1),
                    __mf_12("span", _hoisted_24, __mf_6(unit), 1)
                  ])
                ]),
                _: 2
              }, 1024))
            }), 128))
          ]),
          __mf_14(_component_VSheet, { class: "vs-card vs-events-card pa-3" }, {
            default: __mf_20(() => [
              __mf_12("div", _hoisted_25, [
                __mf_12("h2", _hoisted_26, [
                  __mf_14(_component_VIcon, {
                    icon: "mdi-history",
                    size: "20",
                    class: "mr-1",
                    "aria-hidden": "true"
                  }),
                  _cache[11] || (_cache[11] = __mf_13("最近事件", -1))
                ]),
                __mf_12("span", _hoisted_27, "最近 " + __mf_6(events.value.length) + " 条", 1)
              ]),
              (!events.value.length)
                ? (__mf_17(), __mf_11("p", _hoisted_28, "暂无事件"))
                : (__mf_17(), __mf_9(_component_VList, {
                    key: 1,
                    density: "compact",
                    class: "vs-events pa-0"
                  }, {
                    default: __mf_20(() => [
                      (__mf_17(true), __mf_11(__mf_7, null, __mf_18(events.value, (event) => {
                        return (__mf_17(), __mf_9(_component_VListItem, {
                          key: event.id,
                          class: "px-0"
                        }, {
                          prepend: __mf_20(() => [
                            __mf_14(_component_VIcon, {
                              icon: event.severity === 'critical' ? 'mdi-alert-circle-outline' : event.severity === 'warning' ? 'mdi-alert-outline' : 'mdi-information-outline',
                              color: { critical: 'error', warning: 'warning', info: 'success' }[event.severity] || 'info',
                              size: "20",
                              "aria-label": { critical: '严重', warning: '警告', info: '信息' }[event.severity] || '信息',
                              role: "img"
                            }, null, 8, ["icon", "color", "aria-label"])
                          ]),
                          default: __mf_20(() => [
                            __mf_12("div", _hoisted_29, [
                              __mf_12("span", _hoisted_30, __mf_6(event.title), 1),
                              __mf_12("time", _hoisted_31, __mf_6(__mf_3(shortTime)(event.created_at)), 1)
                            ]),
                            __mf_12("p", _hoisted_32, __mf_6(event.body), 1)
                          ]),
                          _: 2
                        }, 1024))
                      }), 128))
                    ]),
                    _: 1
                  }))
            ]),
            _: 1
          })
        ]),
        __mf_14(_component_VSheet, { class: "vs-card vs-trend pa-4" }, {
          default: __mf_20(() => [
            __mf_12("div", _hoisted_33, [
              __mf_12("h2", _hoisted_34, [
                __mf_14(_component_VIcon, {
                  icon: "mdi-chart-line",
                  size: "20",
                  class: "mr-1",
                  "aria-hidden": "true"
                }),
                _cache[12] || (_cache[12] = __mf_13("趋势 ", -1)),
                __mf_12("span", _hoisted_35, "（最近 " + __mf_6(samples.value.length) + " 条采样）", 1)
              ])
            ]),
            (!chartEmpty.value)
              ? (__mf_17(), __mf_11("div", {
                  key: 0,
                  class: "vs-chart-wrap",
                  onPointermove: onChartMove,
                  onPointerleave: clearChartHover,
                  onPointercancel: clearChartHover
                }, [
                  (__mf_17(), __mf_11("svg", {
                    class: "vs-chart",
                    viewBox: "0 0 1000 210",
                    preserveAspectRatio: "none",
                    role: "img",
                    "aria-label": `已选变量的趋势图：${selectedMetrics.value.map(item => item.label).join('、')}，缺失数据处断开`
                  }, [
                    (__mf_17(true), __mf_11(__mf_7, null, __mf_18(series.value, (item) => {
                      return (__mf_17(), __mf_11("g", {
                        key: item.key,
                        class: __mf_4(`vs-tone-${item.tone}`)
                      }, [
                        (__mf_17(true), __mf_11(__mf_7, null, __mf_18(item.lines, (points, index) => {
                          return (__mf_17(), __mf_11(__mf_7, { key: index }, [
                            __mf_12("polygon", {
                              points: area(points),
                              class: "vs-chart-area"
                            }, null, 8, _hoisted_37),
                            __mf_12("polyline", {
                              points: points,
                              class: "vs-chart-line",
                              style: __mf_5(item.dash ? { strokeDasharray: item.dash } : null)
                            }, null, 12, _hoisted_38),
                            (samples.value.length < 80)
                              ? (__mf_17(true), __mf_11(__mf_7, { key: 0 }, __mf_18(points.split(' '), (point) => {
                                  return (__mf_17(), __mf_11("circle", {
                                    key: point,
                                    cx: point.split(',')[0],
                                    cy: point.split(',')[1],
                                    r: "2.5",
                                    fill: "currentColor"
                                  }, null, 8, _hoisted_39))
                                }), 128))
                              : __mf_10("", true)
                          ], 64))
                        }), 128))
                      ], 2))
                    }), 128)),
                    (hoverPoint.value)
                      ? (__mf_17(), __mf_11(__mf_7, { key: 0 }, [
                          __mf_12("line", {
                            x1: hoverPoint.value.x,
                            x2: hoverPoint.value.x,
                            y1: "6",
                            y2: "204",
                            class: "vs-chart-cursor"
                          }, null, 8, _hoisted_40),
                          (__mf_17(true), __mf_11(__mf_7, null, __mf_18(hoverPoint.value.markers, (marker) => {
                            return (__mf_17(), __mf_11("circle", {
                              key: marker.key,
                              cx: hoverPoint.value.x,
                              cy: marker.y,
                              r: "4.5",
                              class: __mf_4(`vs-tone-${marker.tone}`),
                              fill: "currentColor"
                            }, null, 10, _hoisted_41))
                          }), 128))
                        ], 64))
                      : __mf_10("", true)
                  ], 8, _hoisted_36)),
                  (hoverPoint.value)
                    ? (__mf_17(), __mf_11("div", {
                        key: 0,
                        class: "vs-chart-tip",
                        style: __mf_5({ left: hoverPoint.value.left + '%' }),
                        role: "status"
                      }, [
                        __mf_12("div", _hoisted_42, __mf_6(hoverPoint.value.time), 1),
                        (__mf_17(true), __mf_11(__mf_7, null, __mf_18(hoverPoint.value.values, (value) => {
                          return (__mf_17(), __mf_11("div", {
                            key: value.key,
                            class: "text-caption"
                          }, [
                            __mf_12("span", {
                              class: __mf_4(`vs-tone-${value.tone}`)
                            }, "●", 2),
                            __mf_13(" " + __mf_6(value.label) + " " + __mf_6(value.text), 1)
                          ]))
                        }), 128))
                      ], 4))
                    : __mf_10("", true)
                ], 32))
              : (__mf_17(), __mf_11("p", _hoisted_43, "在设置页勾选要显示的变量，启用插件并完成采样后显示。")),
            __mf_12("div", _hoisted_44, [
              __mf_12("div", _hoisted_45, [
                (__mf_17(true), __mf_11(__mf_7, null, __mf_18(selectedMetrics.value, (item) => {
                  return (__mf_17(), __mf_11("span", {
                    key: item.key,
                    class: __mf_4(["vs-legend-item", `vs-tone-${item.tone}`])
                  }, [
                    (__mf_17(), __mf_11("svg", _hoisted_46, [
                      __mf_12("line", {
                        x1: "1",
                        y1: "3",
                        x2: "21",
                        y2: "3",
                        "stroke-dasharray": item.dash || null
                      }, null, 8, _hoisted_47)
                    ])),
                    __mf_13(" " + __mf_6(item.label) + " (" + __mf_6(item.unit) + ") ", 1)
                  ], 2))
                }), 128))
              ]),
              __mf_12("span", _hoisted_48, "各变量按自身量程归一化 · " + __mf_6(__mf_3(shortTime)(samples.value[0]?.created_at)) + " — " + __mf_6(__mf_3(shortTime)(samples.value.at(-1)?.created_at)), 1)
            ])
          ]),
          _: 1
        }),
        __mf_12("footer", _hoisted_49, "更新于 " + __mf_6(__mf_3(formatTime)(snapshot.value?.checked_at)) + " · " + __mf_6(snapshot.value?.page_refresh_seconds === 0 ? '自动刷新已关闭' : `每 ${snapshot.value?.page_refresh_seconds ?? 15} 秒刷新`) + " · 保留 " + __mf_6(snapshot.value?.retention_days ?? 30) + " 天采样", 1)
      ])
    ])
  ], 8, _hoisted_1))
}
}

};
const Page = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-372f67f1"]]);

export { Page as default };
