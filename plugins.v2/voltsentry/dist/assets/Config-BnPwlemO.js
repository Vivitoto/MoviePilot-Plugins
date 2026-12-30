import { a as _export_sfc, b as __mf_2, D as DEFAULTS, c as __mf_8, d as __mf_16, e as __mf_19, f as __mf_17, g as __mf_11, h as __mf_1, i as __mf_12, j as __mf_14, k as __mf_20, l as __mf_13, m as __mf_7, n as __mf_18, o as __mf_6, p as __mf_9, q as __mf_10, r as __mf_4, s as errorText } from './_plugin-vue_export-helper-BUDaL1PN.js';

const _hoisted_1 = { class: "vs-shell" };
const _hoisted_2 = { class: "vs-head" };
const _hoisted_3 = { class: "vs-actions" };
const _hoisted_4 = { class: "vs-scroll" };
const _hoisted_5 = { class: "text-caption text-medium-emphasis" };
const _hoisted_6 = ["title"];
const _hoisted_7 = { class: "vs-card-title text-subtitle-2 text-medium-emphasis mb-3" };
const _hoisted_8 = {
  key: 0,
  role: "status"
};
const _hoisted_9 = {
  key: 1,
  class: "text-error",
  role: "alert"
};
const _hoisted_10 = {
  key: 2,
  class: "text-success",
  role: "status"
};
const _hoisted_11 = {
  key: 3,
  class: "text-medium-emphasis"
};
const _hoisted_12 = ["id"];
const _hoisted_13 = {
  key: 3,
  class: "vs-notify-test d-flex align-center flex-wrap ga-3 mt-3"
};
const _hoisted_14 = {
  key: 1,
  class: "text-caption text-medium-emphasis"
};


const _sfc_main = {
  __name: 'Config',
  props: {
  initialConfig: { type: Object, default: () => ({}) }, api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: 'VoltSentry' }, sourcePluginId: { type: String, default: '' },
  nativeSubscribe: { type: Function, default: null },
},
  emits: ['save', 'close', 'switch'],
  setup(__props, { emit: __emit }) {

const props = __props;
const emit = __emit;
const config = __mf_2(Object.fromEntries(Object.entries(DEFAULTS).map(([key, value]) => [key, props.initialConfig[key] ?? value])));
const METRIC_LABELS = {
  'battery.charge': '电池电量', 'ups.load': '负载', 'input.voltage': '输入电压', 'output.voltage': '输出电压',
  'battery.voltage': '电池电压', 'output.frequency': '输出频率', 'input.frequency': '输入频率',
  'input.voltage.fault': '故障输入电压', 'battery.runtime': '剩余续航', 'battery.current': '电池电流',
  'output.current': '输出电流', 'ups.temperature': 'UPS 温度', 'ups.realpower': '实际功率',
};
function splitMetrics(value) {
  if (Array.isArray(value)) return value.map(item => String(item).trim()).filter(Boolean)
  return String(value || '').replace('，', ',').split(',').map(item => item.trim()).filter(Boolean)
}
config.value.chart_metrics = splitMetrics(config.value.chart_metrics);
const metricOptions = __mf_2([]);
function metricTitle(key) { return METRIC_LABELS[key] ? `${METRIC_LABELS[key]}（${key}）` : key }
const devices = __mf_2([]);
const probing = __mf_2(false);
const probeError = __mf_2('');
const probeResult = __mf_2('');
const testing = __mf_2(false);
const saving = __mf_2(false);
const notice = __mf_2({ show: false, text: '', color: 'success' });
const testResult = __mf_2(null);
const options = __mf_8(() => devices.value.map(device => ({ title: `${device.name} · ${device.description || device.summary?.model || 'UPS'}`, value: device.name })));
__mf_16(async () => {
  if (!props.api?.get) return
  try {
    const snapshot = await props.api.get(`plugin/${props.pluginId}/status`);
    const available = snapshot?.available_metrics || [];
    const keys = new Set([...available, ...splitMetrics(config.value.chart_metrics)]);
    if (!available.length) Object.keys(METRIC_LABELS).forEach(key => keys.add(key));
    metricOptions.value = [...keys].map(key => ({ title: metricTitle(key), value: key }));
  } catch (failure) { /* 探测失败时仍可手动填写变量名 */ }
});
const sections = [
  { title: 'NUT 连接', icon: 'mdi-lan-connect', fields: [
    { key: 'ups_name', label: 'UPS 标识', help: 'NUT 里 UPS 的名字，探测后自动填入', placeholder: '如 ups0', type: 'device' },
    { key: 'ups_display_name', label: '显示名称', help: '界面与通知使用；留空用 UPS 标识', placeholder: '可选，如书房 NAS UPS' },
  ] },
  { title: '采样', icon: 'mdi-timer-sand', fields: [
    { key: 'poll_interval_seconds', label: '采样间隔（秒）', help: '后台按此间隔自动采样，无需手动触发', type: 'number', min: 5, max: 3600 },
    { key: 'data_retention_days', label: '采样保留天数', help: '超过期限的历史采样自动清理', type: 'number', min: 1, max: 3650 },
    { key: 'page_refresh_seconds', label: '界面刷新（秒）', help: '0 关闭自动刷新；不影响后台采样', type: 'number', min: 0, max: 600 },
  ] },
  { title: '趋势图', icon: 'mdi-chart-line', fields: [
    { key: 'chart_metrics', label: '显示变量', help: '折线图显示的变量；按 UPS 实际上报的数值变量选择', type: 'metrics' },
  ] },
  { title: '通知', icon: 'mdi-bell-ring-outline', fields: [
    { key: 'notify_enabled', label: '启用通知', help: '通过 MoviePilot 通知渠道发送', type: 'switch' },
    { key: 'notify_on_status_change', label: '状态变化通知', help: 'UPS 状态变化时发送提醒', type: 'switch' },
    { key: 'low_battery_threshold', label: '低电量阈值 %', help: '低于此电量触发告警', type: 'number', min: 1, max: 100 },
    { key: 'notify_thresholds', label: '电量提醒阈值', help: '逗号分隔；自动包含低电量阈值' },
    { key: 'notify_cooldown_seconds', label: '冷却时间（秒）', help: '同类通知的最短发送间隔', type: 'number', min: 0, max: 86400 },
    { key: 'notify_repeat_minutes', label: '重复提醒（分）', help: '持续告警的提醒间隔；0 不重复', type: 'number', min: 0, max: 1440 },
  ] },
];
const summary = __mf_8(() => [
  ['NUT', props.initialConfig.nut_host ? `${props.initialConfig.nut_host}:${props.initialConfig.nut_port ?? '--'}` : '--'],
  ['UPS', props.initialConfig.ups_name || '--'],
  ['轮询', props.initialConfig.poll_interval_seconds != null ? `${props.initialConfig.poll_interval_seconds} 秒` : '--'],
]);

async function discover() {
  if (probing.value) return
  probing.value = true;
  probeError.value = '';
  probeResult.value = '';
  try {
    const result = await props.api.post(`plugin/${props.pluginId}/discover`, { host: config.value.nut_host, port: config.value.nut_port });
    if (!result.ok) { probeError.value = result.error || '探测失败'; return }
    devices.value = result.devices || [];
    probeResult.value = `发现 ${devices.value.length} 台 UPS${result.version ? ` · ${result.version}` : ''}`;
    if (!config.value.ups_name && devices.value.length) config.value.ups_name = devices.value[0].name;
  } catch (failure) { probeError.value = errorText(failure); }
  finally { probing.value = false; }
}

async function testNotify() {
  if (testing.value) return
  testing.value = true;
  testResult.value = null;
  try { testResult.value = await props.api.post(`plugin/${props.pluginId}/test_notify`, {}); }
  catch (failure) { testResult.value = { ok: false, error: errorText(failure) }; }
  finally { testing.value = false; }
}

async function save() {
  const values = { ...config.value };
  for (const [key, fallback] of Object.entries(DEFAULTS)) {
    if (typeof fallback === 'number') {
      const value = Number(values[key]);
      values[key] = values[key] !== '' && Number.isFinite(value) ? Math.trunc(value) : fallback;
    }
  }
  if (Array.isArray(values.notify_thresholds)) values.notify_thresholds = values.notify_thresholds.join(',');
  if (Array.isArray(values.chart_metrics)) values.chart_metrics = values.chart_metrics.join(',');
  if (!props.api?.put) {
    emit('save', values);
    return
  }
  saving.value = true;
  try {
    await props.api.put(`plugin/${props.pluginId}`, values);
    emit('saved', values);
    notice.value = { show: true, text: '配置已保存', color: 'success' };
  } catch (err) {
    notice.value = { show: true, text: `保存失败：${errorText(err) || '请求失败'}`, color: 'error' };
  } finally {
    saving.value = false;
  }
}

return (_ctx, _cache) => {
  const _component_VSwitch = __mf_19("VSwitch");
  const _component_VBtn = __mf_19("VBtn");
  const _component_VSheet = __mf_19("VSheet");
  const _component_VDivider = __mf_19("VDivider");
  const _component_VIcon = __mf_19("VIcon");
  const _component_VTextField = __mf_19("VTextField");
  const _component_VCol = __mf_19("VCol");
  const _component_VRow = __mf_19("VRow");
  const _component_VCombobox = __mf_19("VCombobox");
  const _component_VSnackbar = __mf_19("VSnackbar");

  return (__mf_17(), __mf_11("form", {
    class: "vs-config",
    onSubmit: __mf_1(save, ["prevent"])
  }, [
    __mf_12("div", _hoisted_1, [
      __mf_12("header", _hoisted_2, [
        _cache[10] || (_cache[10] = __mf_12("div", { class: "vs-head-title" }, [
          __mf_12("div", { class: "vs-kicker" }, "UPS MONITOR"),
          __mf_12("h1", { class: "text-h5" }, "监控设置")
        ], -1)),
        __mf_12("div", _hoisted_3, [
          __mf_14(_component_VSwitch, {
            modelValue: config.value.enabled,
            "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((config.value.enabled) = $event)),
            label: "启用",
            "aria-label": "启用插件",
            density: "compact",
            "hide-details": "",
            color: "primary",
            class: "vs-enable-switch"
          }, null, 8, ["modelValue"]),
          __mf_14(_component_VBtn, {
            color: "primary",
            variant: "tonal",
            size: "small",
            "prepend-icon": "mdi-monitor-dashboard",
            type: "button",
            onClick: _cache[1] || (_cache[1] = $event => (emit('switch')))
          }, {
            default: __mf_20(() => [...(_cache[8] || (_cache[8] = [
              __mf_13("查看监控", -1)
            ]))]),
            _: 1
          }),
          __mf_14(_component_VBtn, {
            class: "vs-btn-grad",
            color: "primary",
            variant: "tonal",
            size: "small",
            "prepend-icon": "mdi-content-save-outline",
            type: "submit",
            loading: saving.value
          }, {
            default: __mf_20(() => [...(_cache[9] || (_cache[9] = [
              __mf_13("保存", -1)
            ]))]),
            _: 1
          }, 8, ["loading"]),
          __mf_14(_component_VBtn, {
            color: "error",
            variant: "flat",
            size: "small",
            icon: "mdi-close",
            "aria-label": "关闭",
            type: "button",
            onClick: _cache[2] || (_cache[2] = $event => (emit('close')))
          })
        ])
      ]),
      __mf_12("div", _hoisted_4, [
        __mf_14(_component_VSheet, {
          tag: "dl",
          class: "vs-card vs-summary pa-3",
          "aria-label": "已保存的监控配置"
        }, {
          default: __mf_20(() => [
            (__mf_17(true), __mf_11(__mf_7, null, __mf_18(summary.value, ([label, value]) => {
              return (__mf_17(), __mf_11("div", { key: label }, [
                __mf_12("dt", _hoisted_5, __mf_6(label), 1),
                __mf_12("dd", {
                  class: "text-body-2",
                  title: value
                }, __mf_6(value), 9, _hoisted_6)
              ]))
            }), 128))
          ]),
          _: 1
        }),
        __mf_14(_component_VSheet, {
          class: "vs-card vs-form-panel pa-4",
          "aria-label": "监控设置"
        }, {
          default: __mf_20(() => [
            (__mf_17(), __mf_11(__mf_7, null, __mf_18(sections, (section, index) => {
              return __mf_12("section", {
                key: section.title,
                class: "vs-form-section"
              }, [
                index
                  ? (__mf_17(), __mf_9(_component_VDivider, {
                      key: 0,
                      class: "my-3"
                    }))
                  : __mf_10("", true),
                __mf_12("h2", _hoisted_7, [
                  __mf_14(_component_VIcon, {
                    icon: section.icon,
                    size: "20",
                    class: "mr-1",
                    "aria-hidden": "true"
                  }, null, 8, ["icon"]),
                  __mf_13(__mf_6(section.title), 1)
                ]),
                (section.title === 'NUT 连接')
                  ? (__mf_17(), __mf_9(_component_VRow, {
                      key: 1,
                      dense: "",
                      align: "end",
                      class: "vs-probe mb-3"
                    }, {
                      default: __mf_20(() => [
                        __mf_14(_component_VCol, {
                          cols: "8",
                          md: "4"
                        }, {
                          default: __mf_20(() => [
                            __mf_14(_component_VTextField, {
                              id: "vs-nut_host",
                              modelValue: config.value.nut_host,
                              "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((config.value.nut_host) = $event)),
                              label: "NUT 主机",
                              "aria-label": "NUT 主机",
                              placeholder: "主机名或 IP",
                              "persistent-placeholder": "",
                              variant: "outlined",
                              density: "compact",
                              "hide-details": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_14(_component_VCol, {
                          cols: "4",
                          md: "2"
                        }, {
                          default: __mf_20(() => [
                            __mf_14(_component_VTextField, {
                              id: "vs-nut_port",
                              modelValue: config.value.nut_port,
                              "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((config.value.nut_port) = $event)),
                              modelModifiers: { number: true },
                              label: "NUT 端口",
                              "aria-label": "NUT 端口",
                              type: "number",
                              min: "1",
                              max: "65535",
                              variant: "outlined",
                              density: "compact",
                              "hide-details": ""
                            }, null, 8, ["modelValue"])
                          ]),
                          _: 1
                        }),
                        __mf_14(_component_VCol, {
                          cols: "5",
                          md: "2"
                        }, {
                          default: __mf_20(() => [
                            __mf_14(_component_VBtn, {
                              color: "primary",
                              variant: "tonal",
                              type: "button",
                              block: "",
                              loading: probing.value,
                              onClick: discover
                            }, {
                              default: __mf_20(() => [...(_cache[11] || (_cache[11] = [
                                __mf_13("探测 UPS", -1)
                              ]))]),
                              _: 1
                            }, 8, ["loading"])
                          ]),
                          _: 1
                        }),
                        __mf_14(_component_VCol, {
                          cols: "7",
                          md: "4",
                          class: "text-caption vs-probe-result"
                        }, {
                          default: __mf_20(() => [
                            (probing.value)
                              ? (__mf_17(), __mf_11("span", _hoisted_8, "正在探测…"))
                              : (probeError.value)
                                ? (__mf_17(), __mf_11("span", _hoisted_9, __mf_6(probeError.value), 1))
                                : (probeResult.value)
                                  ? (__mf_17(), __mf_11("span", _hoisted_10, __mf_6(probeResult.value), 1))
                                  : (__mf_17(), __mf_11("span", _hoisted_11, "从 NUT 获取 UPS 标识"))
                          ]),
                          _: 1
                        })
                      ]),
                      _: 1
                    }))
                  : __mf_10("", true),
                (section.title === '通知')
                  ? (__mf_17(), __mf_9(_component_VRow, {
                      key: 2,
                      dense: "",
                      class: "vs-notify-switches mb-3"
                    }, {
                      default: __mf_20(() => [
                        (__mf_17(true), __mf_11(__mf_7, null, __mf_18(section.fields.filter(item => item.type === 'switch'), (field) => {
                          return (__mf_17(), __mf_9(_component_VCol, {
                            key: field.key,
                            cols: "6",
                            class: "vs-switch-row"
                          }, {
                            default: __mf_20(() => [
                              __mf_14(_component_VSwitch, {
                                id: `vs-${field.key}`,
                                modelValue: config.value[field.key],
                                "onUpdate:modelValue": $event => ((config.value[field.key]) = $event),
                                label: field.label,
                                "aria-label": field.label,
                                density: "compact",
                                "hide-details": "",
                                color: "primary"
                              }, null, 8, ["id", "modelValue", "onUpdate:modelValue", "label", "aria-label"])
                            ]),
                            _: 2
                          }, 1024))
                        }), 128))
                      ]),
                      _: 2
                    }, 1024))
                  : __mf_10("", true),
                __mf_14(_component_VRow, {
                  dense: "",
                  class: "vs-form-grid",
                  "data-group": section.title
                }, {
                  default: __mf_20(() => [
                    (__mf_17(true), __mf_11(__mf_7, null, __mf_18(section.fields.filter(item => item.type !== 'switch'), (field) => {
                      return (__mf_17(), __mf_9(_component_VCol, {
                        key: field.key,
                        cols: "12",
                        md: field.type === 'metrics' ? 12 : section.title === '通知' ? 3 : section.title === '采样' ? 4 : 6,
                        class: "vs-form-row"
                      }, {
                        default: __mf_20(() => [
                          (field.type === 'metrics')
                            ? (__mf_17(), __mf_9(_component_VCombobox, {
                                key: 0,
                                id: `vs-${field.key}`,
                                modelValue: config.value.chart_metrics,
                                "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((config.value.chart_metrics) = $event)),
                                items: metricOptions.value,
                                "item-title": "title",
                                "item-value": "value",
                                "return-object": false,
                                multiple: "",
                                chips: "",
                                "closable-chips": "",
                                variant: "outlined",
                                density: "compact",
                                "hide-details": "",
                                label: field.label,
                                "aria-label": field.label,
                                "aria-describedby": `vs-${field.key}-hint`
                              }, null, 8, ["id", "modelValue", "items", "label", "aria-label", "aria-describedby"]))
                            : (field.type === 'device')
                              ? (__mf_17(), __mf_9(_component_VCombobox, {
                                  key: 1,
                                  id: `vs-${field.key}`,
                                  modelValue: config.value.ups_name,
                                  "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((config.value.ups_name) = $event)),
                                  items: options.value,
                                  "return-object": false,
                                  label: field.label,
                                  "aria-label": field.label,
                                  placeholder: field.placeholder,
                                  "aria-describedby": `vs-${field.key}-hint`,
                                  "persistent-placeholder": "",
                                  variant: "outlined",
                                  density: "compact",
                                  "hide-details": ""
                                }, null, 8, ["id", "modelValue", "items", "label", "aria-label", "placeholder", "aria-describedby"]))
                              : (field.type === 'number')
                                ? (__mf_17(), __mf_9(_component_VTextField, {
                                    key: 2,
                                    id: `vs-${field.key}`,
                                    modelValue: config.value[field.key],
                                    "onUpdate:modelValue": $event => ((config.value[field.key]) = $event),
                                    modelModifiers: { number: true },
                                    label: field.label,
                                    "aria-label": field.label,
                                    "aria-describedby": `vs-${field.key}-hint`,
                                    type: "number",
                                    min: field.min,
                                    max: field.max,
                                    variant: "outlined",
                                    density: "compact",
                                    "hide-details": ""
                                  }, null, 8, ["id", "modelValue", "onUpdate:modelValue", "label", "aria-label", "aria-describedby", "min", "max"]))
                                : (__mf_17(), __mf_9(_component_VTextField, {
                                    key: 3,
                                    id: `vs-${field.key}`,
                                    modelValue: config.value[field.key],
                                    "onUpdate:modelValue": $event => ((config.value[field.key]) = $event),
                                    label: field.label,
                                    "aria-label": field.label,
                                    "aria-describedby": `vs-${field.key}-hint`,
                                    placeholder: field.placeholder,
                                    "persistent-placeholder": "",
                                    variant: "outlined",
                                    density: "compact",
                                    "hide-details": ""
                                  }, null, 8, ["id", "modelValue", "onUpdate:modelValue", "label", "aria-label", "aria-describedby", "placeholder"])),
                          __mf_12("div", {
                            id: `vs-${field.key}-hint`,
                            class: "text-caption text-medium-emphasis mt-1"
                          }, __mf_6(field.help), 9, _hoisted_12)
                        ]),
                        _: 2
                      }, 1032, ["md"]))
                    }), 128))
                  ]),
                  _: 2
                }, 1032, ["data-group"]),
                (section.title === '通知')
                  ? (__mf_17(), __mf_11("div", _hoisted_13, [
                      __mf_14(_component_VBtn, {
                        color: "primary",
                        variant: "tonal",
                        type: "button",
                        loading: testing.value,
                        onClick: testNotify
                      }, {
                        default: __mf_20(() => [...(_cache[12] || (_cache[12] = [
                          __mf_13("发送测试通知", -1)
                        ]))]),
                        _: 1
                      }, 8, ["loading"]),
                      (testResult.value)
                        ? (__mf_17(), __mf_11("span", {
                            key: 0,
                            class: __mf_4(["text-caption", testResult.value.ok ? 'text-success' : 'text-error']),
                            role: "status"
                          }, __mf_6(testResult.value.ok ? '已提交至 MoviePilot 通知渠道，请检查接收端。' : testResult.value.error), 3))
                        : (__mf_17(), __mf_11("span", _hoisted_14, "使用已保存的通知配置"))
                    ]))
                  : __mf_10("", true)
              ])
            }), 64))
          ]),
          _: 1
        })
      ])
    ]),
    __mf_14(_component_VSnackbar, {
      modelValue: notice.value.show,
      "onUpdate:modelValue": _cache[7] || (_cache[7] = $event => ((notice.value.show) = $event)),
      timeout: 2400,
      color: notice.value.color,
      location: "bottom",
      variant: "tonal",
      class: "vs-snackbar"
    }, {
      default: __mf_20(() => [
        __mf_13(__mf_6(notice.value.text), 1)
      ]),
      _: 1
    }, 8, ["modelValue", "color"])
  ], 32))
}
}

};
const Config = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-de9f6fdb"]]);

export { Config as default };
