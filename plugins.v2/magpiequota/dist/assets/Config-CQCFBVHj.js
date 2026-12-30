import { a as _export_sfc, b as __mf_2, c as __mf_8, e as errorText, d as __mf_19, f as __mf_16, g as __mf_17, h as __mf_11, i as __mf_12, j as __mf_14, k as __mf_21, l as __mf_13, m as __mf_6, n as __mf_9, o as __mf_10, p as __mf_20, q as __mf_4, u as unwrapResponse } from './_plugin-vue_export-helper-DiGLDDao.js';

const _hoisted_1 = { class: "mq-root mq-config" };
const _hoisted_2 = { class: "mq-header" };
const _hoisted_3 = { class: "mq-header__identity" };
const _hoisted_4 = { class: "mq-header__icon" };
const _hoisted_5 = { class: "mq-header__actions" };
const _hoisted_6 = { class: "mq-scroll" };
const _hoisted_7 = { "aria-label": "网关" };
const _hoisted_8 = { class: "mq-section-title" };
const _hoisted_9 = { class: "text-caption text-medium-emphasis mt-2" };
const _hoisted_10 = { "aria-label": "监控范围" };
const _hoisted_11 = { class: "mq-section-title" };
const _hoisted_12 = {
  key: 0,
  class: "text-error"
};
const _hoisted_13 = { key: 1 };
const _hoisted_14 = {
  key: 2,
  class: "text-medium-emphasis"
};
const _hoisted_15 = { "aria-label": "阈值与通知" };
const _hoisted_16 = { class: "mq-section-title" };
const _hoisted_17 = { class: "mq-switches mt-3" };
const _hoisted_18 = { "aria-label": "运行" };
const _hoisted_19 = { class: "mq-section-title" };


const _sfc_main = {
  __name: 'Config',
  props: {
  initialConfig: { type: Object, default: () => ({}) },
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: '' },
  sourcePluginId: { type: String, default: '' },
  nativeSubscribe: { type: Function, default: null },
},
  emits: ['save', 'saved', 'close', 'switch'],
  setup(__props, { emit: __emit }) {

const props = __props;

const emit = __emit;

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
};

const config = __mf_2({ ...DEFAULTS, ...(props.initialConfig || {}) });
const probe = __mf_2({ accounts: [], windows: [], error: null });
const probing = __mf_2(false);
const testing = __mf_2(false);
const testResult = __mf_2(null);
const saving = __mf_2(false);
const notice = __mf_2({ show: false, text: '', color: 'success' });
let noticeTimer;
/** 在当前插件页面内弹出保存结果提示，2.4 秒后自动消失。 */
function showNotice(text, color) {
  notice.value = { show: true, text, color };
  clearTimeout(noticeTimer);
  noticeTimer = setTimeout(() => { notice.value = { ...notice.value, show: false }; }, 2400);
}

const accountOptions = __mf_8(() =>
  (probe.value.accounts || []).map(account => ({
    title: `${account.display_name}${account.provider ? ` · ${account.provider}` : ''}${account.last ? '（当前账号）' : ''}`,
    value: account.display_name,
  })),
);
const windowOptions = __mf_8(() => probe.value.windows || []);
const probeError = __mf_8(() => errorText(probe.value.error));

/** MP 宿主注册了 VCronField（可视化 cron 编辑器）；旧版宿主回退到普通输入框。 */
const cronField = __mf_8(() =>
  __mf_19('VCronField') !== 'VCronField' ? 'VCronField' : 'VTextField',
);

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
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback
}

/** 探测账号与窗口，刷新下拉选项。 */
async function loadWindows() {
  if (probing.value) return
  probing.value = true;
  try {
    const data = await props.api.post(`plugin/${props.pluginId}/windows`, {
      base_url: String(config.value.base_url || '').trim(),
      api_key: String(config.value.api_key || '').trim(),
    });
    probe.value = unwrapResponse(data) || { accounts: [], windows: [], error: null };
  } catch (err) {
    probe.value = { accounts: [], windows: [], error: { type: '请求失败', status: err?.status || null } };
  } finally {
    probing.value = false;
  }
}

/** 测试连接，直接使用当前表单里的配置，后端只回传账号与窗口数量。 */
async function testConnection() {
  if (testing.value) return
  testing.value = true;
  testResult.value = null;
  try {
    const data = unwrapResponse(await props.api.post(`plugin/${props.pluginId}/test`, {
      base_url: String(config.value.base_url || '').trim(),
      api_key: String(config.value.api_key || '').trim(),
    }));
    testResult.value = data?.success
      ? { ok: true, message: `连接成功：${data.accounts} 个账号，${data.windows} 个窗口` }
      : { ok: false, message: `连接失败：${errorText(data?.error) || '未知错误'}` };
  } catch (err) {
    testResult.value = { ok: false, message: `请求失败（HTTP ${err?.status || '未知'}）` };
  } finally {
    testing.value = false;
  }
}

/** 保存配置：写回插件配置并留在当前窗口，由宿主刷新卡片状态。 */
async function saveConfig() {
  const payload = {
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
  };
  if (!props.api?.put) {
    emit('save', payload);
    return
  }
  saving.value = true;
  try {
    await props.api.put(`plugin/${props.pluginId}`, payload);
    emit('saved', payload);
    showNotice('配置已保存', 'success');
  } catch (err) {
    showNotice(`保存失败：${errorText(err) || '请求失败'}`, 'error');
  } finally {
    saving.value = false;
  }
}

__mf_16(() => {
  // 打开配置页时顺手探测一次账号与窗口，失败不影响表单填写
  void loadWindows();
});

return (_ctx, _cache) => {
  const _component_VIcon = __mf_19("VIcon");
  const _component_VSwitch = __mf_19("VSwitch");
  const _component_VBtn = __mf_19("VBtn");
  const _component_VSheet = __mf_19("VSheet");
  const _component_VTextField = __mf_19("VTextField");
  const _component_VCol = __mf_19("VCol");
  const _component_VRow = __mf_19("VRow");
  const _component_VAlert = __mf_19("VAlert");
  const _component_VDivider = __mf_19("VDivider");
  const _component_VSelect = __mf_19("VSelect");
  const _component_VCombobox = __mf_19("VCombobox");

  return (__mf_17(), __mf_11("div", _hoisted_1, [
    __mf_12("header", _hoisted_2, [
      __mf_12("div", _hoisted_3, [
        __mf_12("div", _hoisted_4, [
          __mf_14(_component_VIcon, {
            icon: "mdi-tune-variant",
            size: "24"
          })
        ]),
        _cache[17] || (_cache[17] = __mf_12("div", null, [
          __mf_12("div", { class: "mq-eyebrow" }, "MAGPIE QUOTA"),
          __mf_12("h1", { class: "text-h5" }, "Magpie 额度监控 设置")
        ], -1))
      ]),
      __mf_12("div", _hoisted_5, [
        __mf_14(_component_VSwitch, {
          modelValue: config.value.enabled,
          "onUpdate:modelValue": _cache[0] || (_cache[0] = $event => ((config.value.enabled) = $event)),
          label: "启用",
          color: "primary",
          density: "compact",
          "hide-details": ""
        }, null, 8, ["modelValue"]),
        __mf_14(_component_VBtn, {
          size: "small",
          variant: "tonal",
          color: "primary",
          "prepend-icon": "mdi-gauge",
          onClick: _cache[1] || (_cache[1] = () => emit('switch'))
        }, {
          default: __mf_21(() => [...(_cache[18] || (_cache[18] = [
            __mf_13("查看额度", -1)
          ]))]),
          _: 1
        }),
        __mf_14(_component_VBtn, {
          class: "mq-btn-grad",
          size: "small",
          variant: "tonal",
          color: "primary",
          "prepend-icon": "mdi-content-save-outline",
          loading: saving.value,
          onClick: saveConfig
        }, {
          default: __mf_21(() => [...(_cache[19] || (_cache[19] = [
            __mf_13("保存", -1)
          ]))]),
          _: 1
        }, 8, ["loading"]),
        __mf_14(_component_VBtn, {
          size: "small",
          variant: "flat",
          color: "error",
          icon: "mdi-close",
          "aria-label": "关闭",
          onClick: _cache[2] || (_cache[2] = () => emit('close'))
        })
      ])
    ]),
    __mf_12("div", _hoisted_6, [
      __mf_14(_component_VSheet, {
        tag: "dl",
        class: "mq-card mq-summary pa-3",
        "aria-label": "当前表单摘要"
      }, {
        default: __mf_21(() => [
          __mf_12("div", null, [
            _cache[20] || (_cache[20] = __mf_12("dt", { class: "text-caption text-medium-emphasis" }, "网关", -1)),
            __mf_12("dd", null, __mf_6(config.value.base_url || '未配置'), 1)
          ]),
          __mf_12("div", null, [
            _cache[21] || (_cache[21] = __mf_12("dt", { class: "text-caption text-medium-emphasis" }, "阈值", -1)),
            __mf_12("dd", null, "剩余 ≤ " + __mf_6(config.value.threshold) + __mf_6(config.value.threshold_mode === 'percent' ? '%' : '（绝对值）'), 1)
          ]),
          __mf_12("div", null, [
            _cache[22] || (_cache[22] = __mf_12("dt", { class: "text-caption text-medium-emphasis" }, "刷新间隔", -1)),
            __mf_12("dd", null, __mf_6(Number(config.value.page_refresh_seconds) ? `${config.value.page_refresh_seconds} 秒` : '已关闭自动刷新'), 1)
          ])
        ]),
        _: 1
      }),
      __mf_14(_component_VSheet, { class: "mq-card pa-3" }, {
        default: __mf_21(() => [
          __mf_12("section", _hoisted_7, [
            __mf_12("h2", _hoisted_8, [
              __mf_14(_component_VIcon, {
                icon: "mdi-lan-connect",
                size: "20"
              }),
              _cache[23] || (_cache[23] = __mf_13("网关", -1))
            ]),
            __mf_14(_component_VRow, {
              dense: "",
              align: "center"
            }, {
              default: __mf_21(() => [
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VTextField, {
                      modelValue: config.value.base_url,
                      "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((config.value.base_url) = $event)),
                      label: "网关地址",
                      placeholder: "http://127.0.0.1:3425",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "5"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VTextField, {
                      modelValue: config.value.api_key,
                      "onUpdate:modelValue": _cache[4] || (_cache[4] = $event => ((config.value.api_key) = $event)),
                      label: "API Key",
                      type: "password",
                      autocomplete: "new-password",
                      placeholder: "留空表示不修改",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "3"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VBtn, {
                      block: "",
                      size: "small",
                      variant: "tonal",
                      color: "primary",
                      "prepend-icon": "mdi-lan-connect",
                      loading: testing.value,
                      onClick: testConnection
                    }, {
                      default: __mf_21(() => [...(_cache[24] || (_cache[24] = [
                        __mf_13("测试连接", -1)
                      ]))]),
                      _: 1
                    }, 8, ["loading"])
                  ]),
                  _: 1
                })
              ]),
              _: 1
            }),
            __mf_12("p", _hoisted_9, "在 Magpie 管理页「网关 → 网关密钥」创建并复制密钥。" + __mf_6(config.value.api_key_set ? '已经保存过密钥，留空表示继续使用原密钥。' : '留空将无法读取额度。'), 1),
            (testResult.value)
              ? (__mf_17(), __mf_9(_component_VAlert, {
                  key: 0,
                  class: "mt-3",
                  type: testResult.value.ok ? 'success' : 'error',
                  variant: "tonal",
                  density: "compact",
                  role: "status"
                }, {
                  default: __mf_21(() => [
                    __mf_13(__mf_6(testResult.value.message), 1)
                  ]),
                  _: 1
                }, 8, ["type"]))
              : __mf_10("", true)
          ]),
          __mf_14(_component_VDivider, { class: "my-4" }),
          __mf_12("section", _hoisted_10, [
            __mf_12("h2", _hoisted_11, [
              __mf_14(_component_VIcon, {
                icon: "mdi-filter-outline",
                size: "20"
              }),
              _cache[25] || (_cache[25] = __mf_13("监控范围", -1))
            ]),
            __mf_14(_component_VRow, {
              dense: "",
              align: "center"
            }, {
              default: __mf_21(() => [
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VSelect, {
                      modelValue: config.value.account_mode,
                      "onUpdate:modelValue": _cache[5] || (_cache[5] = $event => ((config.value.account_mode) = $event)),
                      items: [{ title: '仅当前账号', value: 'active' }, { title: '全部账号', value: 'all' }, { title: '指定账号', value: 'selected' }],
                      label: "账号范围",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VBtn, {
                      block: "",
                      size: "small",
                      variant: "tonal",
                      color: "primary",
                      "prepend-icon": "mdi-magnify",
                      loading: probing.value,
                      onClick: loadWindows
                    }, {
                      default: __mf_21(() => [...(_cache[26] || (_cache[26] = [
                        __mf_13("探测账号与窗口", -1)
                      ]))]),
                      _: 1
                    }, 8, ["loading"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4",
                  class: "text-caption",
                  "aria-live": "polite"
                }, {
                  default: __mf_21(() => [
                    (probeError.value)
                      ? (__mf_17(), __mf_11("span", _hoisted_12, "探测失败：" + __mf_6(probeError.value), 1))
                      : (probe.value.accounts?.length)
                        ? (__mf_17(), __mf_11("span", _hoisted_13, "已探测 " + __mf_6(probe.value.accounts.length) + " 个账号 / " + __mf_6(probe.value.windows.length) + " 个窗口", 1))
                        : (__mf_17(), __mf_11("span", _hoisted_14, "探测当前网关的账号与额度窗口"))
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, { cols: "12" }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VCombobox, {
                      modelValue: config.value.selected_accounts,
                      "onUpdate:modelValue": _cache[6] || (_cache[6] = $event => ((config.value.selected_accounts) = $event)),
                      items: accountOptions.value,
                      "item-title": "title",
                      "item-value": "value",
                      label: "指定账号（指定模式生效）",
                      multiple: "",
                      chips: "",
                      "closable-chips": "",
                      disabled: config.value.account_mode !== 'selected',
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue", "items", "disabled"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, { cols: "12" }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VCombobox, {
                      modelValue: config.value.monitor_windows,
                      "onUpdate:modelValue": _cache[7] || (_cache[7] = $event => ((config.value.monitor_windows) = $event)),
                      items: windowOptions.value,
                      label: "监控窗口（留空自动选择）",
                      multiple: "",
                      chips: "",
                      "closable-chips": "",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue", "items"])
                  ]),
                  _: 1
                })
              ]),
              _: 1
            }),
            _cache[27] || (_cache[27] = __mf_12("p", { class: "text-caption text-medium-emphasis mt-2" }, "留空时按 Total credits → Extra credits → 首个非辅助窗口自动选择。", -1))
          ]),
          __mf_14(_component_VDivider, { class: "my-4" }),
          __mf_12("section", _hoisted_15, [
            __mf_12("h2", _hoisted_16, [
              __mf_14(_component_VIcon, {
                icon: "mdi-bell-outline",
                size: "20"
              }),
              _cache[28] || (_cache[28] = __mf_13("阈值与通知", -1))
            ]),
            __mf_14(_component_VRow, { dense: "" }, {
              default: __mf_21(() => [
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VSelect, {
                      modelValue: config.value.threshold_mode,
                      "onUpdate:modelValue": _cache[8] || (_cache[8] = $event => ((config.value.threshold_mode) = $event)),
                      items: [{ title: '剩余百分比', value: 'percent' }, { title: '剩余绝对值', value: 'absolute' }],
                      label: "阈值口径",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  sm: "6",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VTextField, {
                      modelValue: config.value.threshold,
                      "onUpdate:modelValue": _cache[9] || (_cache[9] = $event => ((config.value.threshold) = $event)),
                      label: "阈值",
                      type: "number",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  sm: "6",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VTextField, {
                      modelValue: config.value.cooldown_minutes,
                      "onUpdate:modelValue": _cache[10] || (_cache[10] = $event => ((config.value.cooldown_minutes) = $event)),
                      label: "重复提醒间隔（分钟）",
                      type: "number",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                })
              ]),
              _: 1
            }),
            __mf_12("div", _hoisted_17, [
              __mf_14(_component_VSwitch, {
                modelValue: config.value.notify,
                "onUpdate:modelValue": _cache[11] || (_cache[11] = $event => ((config.value.notify) = $event)),
                label: "低额度时通知",
                color: "primary",
                density: "compact",
                "hide-details": ""
              }, null, 8, ["modelValue"]),
              __mf_14(_component_VSwitch, {
                modelValue: config.value.notify_recover,
                "onUpdate:modelValue": _cache[12] || (_cache[12] = $event => ((config.value.notify_recover) = $event)),
                label: "额度恢复后通知",
                color: "primary",
                density: "compact",
                "hide-details": ""
              }, null, 8, ["modelValue"]),
              __mf_14(_component_VSwitch, {
                modelValue: config.value.notify_error,
                "onUpdate:modelValue": _cache[13] || (_cache[13] = $event => ((config.value.notify_error) = $event)),
                label: "接口异常时通知",
                color: "primary",
                density: "compact",
                "hide-details": ""
              }, null, 8, ["modelValue"]),
              __mf_14(_component_VSwitch, {
                modelValue: config.value.notify_once,
                "onUpdate:modelValue": _cache[14] || (_cache[14] = $event => ((config.value.notify_once) = $event)),
                label: "只提醒一次",
                color: "primary",
                density: "compact",
                "hide-details": ""
              }, null, 8, ["modelValue"])
            ])
          ]),
          __mf_14(_component_VDivider, { class: "my-4" }),
          __mf_12("section", _hoisted_18, [
            __mf_12("h2", _hoisted_19, [
              __mf_14(_component_VIcon, {
                icon: "mdi-clock-outline",
                size: "20"
              }),
              _cache[29] || (_cache[29] = __mf_13("运行", -1))
            ]),
            __mf_14(_component_VRow, {
              dense: "",
              align: "center"
            }, {
              default: __mf_21(() => [
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    (__mf_17(), __mf_9(__mf_20(cronField.value), {
                      modelValue: config.value.cron,
                      "onUpdate:modelValue": _cache[15] || (_cache[15] = $event => ((config.value.cron) = $event)),
                      label: "巡检 cron",
                      placeholder: "*/30 * * * *",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"]))
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4"
                }, {
                  default: __mf_21(() => [
                    __mf_14(_component_VTextField, {
                      modelValue: config.value.page_refresh_seconds,
                      "onUpdate:modelValue": _cache[16] || (_cache[16] = $event => ((config.value.page_refresh_seconds) = $event)),
                      label: "详情页刷新（秒，0 关闭）",
                      type: "number",
                      variant: "outlined",
                      density: "compact",
                      "hide-details": ""
                    }, null, 8, ["modelValue"])
                  ]),
                  _: 1
                }),
                __mf_14(_component_VCol, {
                  cols: "12",
                  md: "4"
                }, {
                  default: __mf_21(() => [...(_cache[30] || (_cache[30] = [
                    __mf_12("p", { class: "text-caption text-medium-emphasis" }, "巡检按 cron 执行；详情页刷新间隔设为 0 时关闭自动刷新。", -1)
                  ]))]),
                  _: 1
                })
              ]),
              _: 1
            })
          ])
        ]),
        _: 1
      }),
      _cache[31] || (_cache[31] = __mf_12("p", { class: "text-caption text-medium-emphasis" }, "测试与探测使用当前表单里的网关地址和密钥，不会改动已保存配置。", -1))
    ]),
    (notice.value.show)
      ? (__mf_17(), __mf_11("div", {
          key: 0,
          class: __mf_4(["mq-toast", `is-${notice.value.color}`]),
          role: "status",
          "aria-live": "polite"
        }, __mf_6(notice.value.text), 3))
      : __mf_10("", true)
  ]))
}
}

};
const Config = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-ce0e0985"]]);

export { Config as default };
