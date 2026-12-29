import { a as _export_sfc, b as __mf_2, c as __mf_8, e as errorText, q as formatTime, f as __mf_16, r as __mf_15, d as __mf_19, g as __mf_17, h as __mf_11, i as __mf_12, j as __mf_14, n as __mf_9, k as __mf_21, l as __mf_13, m as __mf_6, o as __mf_10, s as __mf_3, t as __mf_4, v as __mf_7, w as __mf_18, x as __mf_5, y as formatAmount, z as formatPercent, A as __mf_22, B as __mf_1, u as unwrapResponse } from './_plugin-vue_export-helper-DknqZlSR.js';

const _hoisted_1 = { class: "mq-root mq-page" };
const _hoisted_2 = { class: "mq-header" };
const _hoisted_3 = { class: "mq-header__identity" };
const _hoisted_4 = { class: "mq-header__icon" };
const _hoisted_5 = { class: "mq-title-row" };
const _hoisted_6 = { class: "mq-header__actions" };
const _hoisted_7 = { class: "mq-scroll" };
const _hoisted_8 = { class: "mq-context text-caption text-medium-emphasis" };
const _hoisted_9 = { key: 0 };
const _hoisted_10 = { key: 1 };
const _hoisted_11 = { key: 2 };
const _hoisted_12 = {
  class: "mq-metrics",
  "aria-label": "额度概览"
};
const _hoisted_13 = { class: "text-h6" };
const _hoisted_14 = { class: "text-h6" };
const _hoisted_15 = { class: "text-h6" };
const _hoisted_16 = {
  key: 0,
  class: "mq-section-title"
};
const _hoisted_17 = { class: "mq-total-row__unit" };
const _hoisted_18 = ["aria-label", "aria-valuenow"];
const _hoisted_19 = ["title"];
const _hoisted_20 = { class: "mq-total-row__amount text-medium-emphasis" };
const _hoisted_21 = { class: "mq-total-row__pct" };
const _hoisted_22 = { class: "mq-section-title" };
const _hoisted_23 = {
  key: 0,
  class: "mq-empty text-medium-emphasis"
};
const _hoisted_24 = ["aria-expanded", "onClick"];
const _hoisted_25 = { class: "mq-card__identity" };
const _hoisted_26 = { class: "mq-card__meta" };
const _hoisted_27 = { class: "text-caption text-medium-emphasis" };
const _hoisted_28 = {
  key: 0,
  class: "text-caption"
};
const _hoisted_29 = {
  key: 1,
  class: "mq-bar mq-bar--mini",
  "aria-hidden": "true"
};
const _hoisted_30 = { class: "mq-windows" };
const _hoisted_31 = {
  key: 0,
  class: "mq-balance"
};
const _hoisted_32 = { class: "mq-win__top" };
const _hoisted_33 = { class: "mq-win__name" };
const _hoisted_34 = { class: "mq-win__values" };
const _hoisted_35 = {
  key: 0,
  class: "text-medium-emphasis"
};
const _hoisted_36 = {
  key: 0,
  class: "ml-1"
};
const _hoisted_37 = {
  key: 1,
  class: "text-medium-emphasis"
};
const _hoisted_38 = { class: "text-h6" };
const _hoisted_39 = ["aria-label", "aria-valuenow"];
const _hoisted_40 = {
  key: 0,
  class: "mq-win__foot text-caption text-medium-emphasis"
};
const _hoisted_41 = { key: 0 };
const _hoisted_42 = { key: 1 };

// 宿主传入的实例标识与认证 API，插件分身同样可用。

const _sfc_main = {
  __name: 'Page',
  props: {
  api: { type: Object, default: () => ({}) },
  pluginId: { type: String, default: '' },
  sourcePluginId: { type: String, default: '' },
  nativeSubscribe: { type: Function, default: null },
},
  emits: ['action', 'switch', 'close'],
  setup(__props, { emit: __emit }) {

const props = __props;

const emit = __emit;

const snapshot = __mf_2({ accounts: [], error: null });
const loading = __mf_2(false);
const refreshing = __mf_2(false);

let ticker;

const accounts = __mf_8(() => snapshot.value.accounts || []);
const aggregate = __mf_8(() => snapshot.value.aggregate || null);
const refreshSeconds = __mf_8(() => Math.max(0, Number(snapshot.value.page_refresh_seconds) || 0));
const errorMessage = __mf_8(() => errorText(snapshot.value.error));
const checkedAt = __mf_8(() => formatTime(snapshot.value.checked_at));
const thresholdText = __mf_8(() => {
  const threshold = snapshot.value.threshold || {};
  if (threshold.value === undefined || threshold.value === null) return ''
  return threshold.mode === 'absolute'
    ? `阈值剩余 ≤ ${threshold.value}`
    : `阈值剩余 ≤ ${threshold.value}%`
});
const totalGroups = __mf_8(() => aggregate.value?.groups || []);

/** 汇总当前快照的账号、监控窗口与最低剩余，供顶部概览展示。 */
const summary = __mf_8(() => {
  const all = accounts.value.flatMap(account => account.windows || []);
  const watched = all.filter(window => window.watched);
  const remaining = watched
    .map(window => window.remaining)
    .filter(value => typeof value === 'number' && Number.isFinite(value));
  const times = watched
    .flatMap(window => [window.resets_at, window.runs_out_at])
    .filter(Boolean)
    .sort();
  return {
    accountCount: accounts.value.length,
    watchedCount: watched.length,
    lowCount: watched.filter(window => window.low).length,
    lowest: remaining.length ? Math.min(...remaining) : null,
    nextReset: times[0] || null,
  }
});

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
    .map(window => window.remaining);
  return values.length ? Math.min(...values) : null
}

// 账号默认折叠，点击标题展开明细
const expanded = __mf_2({});

/** 切换单个账号的展开状态。 */
function toggleAccount(key) {
  expanded.value = { ...expanded.value, [key]: !expanded.value[key] };
}

/** 判断账号是否展开。 */
function isExpanded(key) {
  return Boolean(expanded.value[key])
}

/** 读取一次额度快照，供页面首次加载与定时轮询共用。 */
async function load() {
  if (loading.value) return
  loading.value = true;
  try {
    const data = await props.api.get(`plugin/${props.pluginId}/status`);
    snapshot.value = unwrapResponse(data) || { accounts: [], error: null };
  } catch (err) {
    // 轮询失败时保留上一次成功读数，避免窗口整页清空后重建造成跳动
    snapshot.value = {
      ...(snapshot.value || {}),
      accounts: snapshot.value?.accounts || [],
      error: { type: '请求失败', status: err?.status || null },
    };
  } finally {
    loading.value = false;
  }
}

/** 手动触发一次巡检，结果直接回填到页面。 */
async function refresh() {
  if (refreshing.value) return
  refreshing.value = true;
  try {
    const data = await props.api.post(`plugin/${props.pluginId}/refresh`);
    const result = unwrapResponse(data);
    if (result) snapshot.value = result;
    emit('action');
  } catch (err) {
    snapshot.value = {
      ...(snapshot.value || {}),
      accounts: snapshot.value?.accounts || [],
      error: { type: '请求失败', status: err?.status || null },
    };
  } finally {
    refreshing.value = false;
  }
}

/** 按配置间隔启动轮询；间隔为 0 时不启动。 */
function startTicker(seconds) {
  stopTicker();
  if (!seconds || seconds <= 0) return
  ticker = window.setInterval(() => {
    // 页面不在前台时跳过，避免后台空转
    if (document.hidden) return
    void load();
  }, seconds * 1000);
}

/** 停止轮询，页面关闭时调用。 */
function stopTicker() {
  if (ticker) {
    window.clearInterval(ticker);
    ticker = undefined;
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

__mf_16(async () => {
  await load();
  startTicker(refreshSeconds.value);
});

// 关闭详情弹窗时组件卸载，轮询立即停止
__mf_15(() => stopTicker());

return (_ctx, _cache) => {
  const _component_VIcon = __mf_19("VIcon");
  const _component_VChip = __mf_19("VChip");
  const _component_VBtn = __mf_19("VBtn");
  const _component_VProgressLinear = __mf_19("VProgressLinear");
  const _component_VAlert = __mf_19("VAlert");
  const _component_VSheet = __mf_19("VSheet");

  return (__mf_17(), __mf_11("div", _hoisted_1, [
    __mf_12("header", _hoisted_2, [
      __mf_12("div", _hoisted_3, [
        __mf_12("div", _hoisted_4, [
          __mf_14(_component_VIcon, {
            icon: "mdi-gauge",
            size: "24"
          })
        ]),
        __mf_12("div", null, [
          _cache[4] || (_cache[4] = __mf_12("div", { class: "mq-eyebrow" }, "MAGPIE QUOTA", -1)),
          __mf_12("div", _hoisted_5, [
            _cache[3] || (_cache[3] = __mf_12("h1", { class: "text-h5" }, "Magpie 额度监控", -1)),
            (summary.value.lowCount)
              ? (__mf_17(), __mf_9(_component_VChip, {
                  key: 0,
                  size: "small",
                  color: "error",
                  variant: "tonal",
                  "prepend-icon": "mdi-alert-circle-outline"
                }, {
                  default: __mf_21(() => [
                    __mf_13(__mf_6(summary.value.lowCount) + " 项低于阈值", 1)
                  ]),
                  _: 1
                }))
              : (__mf_17(), __mf_9(_component_VChip, {
                  key: 1,
                  size: "small",
                  color: "success",
                  variant: "tonal",
                  "prepend-icon": "mdi-check-circle-outline"
                }, {
                  default: __mf_21(() => [...(_cache[2] || (_cache[2] = [
                    __mf_13("额度正常", -1)
                  ]))]),
                  _: 1
                }))
          ])
        ])
      ]),
      __mf_12("div", _hoisted_6, [
        __mf_14(_component_VBtn, {
          class: "mq-primary mq-refresh-btn",
          size: "small",
          variant: "tonal",
          color: "primary",
          "prepend-icon": "mdi-refresh",
          loading: refreshing.value,
          "aria-label": "立即巡检",
          onClick: refresh
        }, {
          default: __mf_21(() => [...(_cache[5] || (_cache[5] = [
            __mf_12("span", { class: "mq-btn-label" }, "立即巡检", -1)
          ]))]),
          _: 1
        }, 8, ["loading"]),
        __mf_14(_component_VBtn, {
          size: "small",
          variant: "tonal",
          color: "primary",
          icon: "mdi-cog-outline",
          "aria-label": "配置",
          onClick: _cache[0] || (_cache[0] = () => emit('switch'))
        }),
        __mf_14(_component_VBtn, {
          size: "small",
          variant: "flat",
          color: "error",
          icon: "mdi-close",
          "aria-label": "关闭",
          onClick: _cache[1] || (_cache[1] = () => emit('close'))
        })
      ])
    ]),
    (loading.value)
      ? (__mf_17(), __mf_9(_component_VProgressLinear, {
          key: 0,
          class: "mq-progress",
          indeterminate: "",
          color: "primary",
          height: "2",
          "aria-label": "正在读取额度"
        }))
      : __mf_10("", true),
    __mf_12("div", _hoisted_7, [
      __mf_12("p", _hoisted_8, [
        __mf_13(__mf_6(snapshot.value.gateway || '未配置网关'), 1),
        (thresholdText.value)
          ? (__mf_17(), __mf_11("span", _hoisted_9, " · " + __mf_6(thresholdText.value), 1))
          : __mf_10("", true),
        (refreshSeconds.value)
          ? (__mf_17(), __mf_11("span", _hoisted_10, " · 每 " + __mf_6(refreshSeconds.value) + " 秒刷新", 1))
          : __mf_10("", true),
        __mf_13(" · 上次刷新 " + __mf_6(checkedAt.value), 1),
        (summary.value.nextReset)
          ? (__mf_17(), __mf_11("span", _hoisted_11, " · 下次重置 " + __mf_6(__mf_3(formatTime)(summary.value.nextReset)), 1))
          : __mf_10("", true)
      ]),
      (errorMessage.value)
        ? (__mf_17(), __mf_9(_component_VAlert, {
            key: 0,
            type: "error",
            variant: "tonal",
            density: "compact"
          }, {
            append: __mf_21(() => [
              __mf_14(_component_VBtn, {
                size: "small",
                variant: "tonal",
                color: "primary",
                "prepend-icon": "mdi-refresh",
                loading: loading.value,
                onClick: load
              }, {
                default: __mf_21(() => [...(_cache[6] || (_cache[6] = [
                  __mf_13("重试", -1)
                ]))]),
                _: 1
              }, 8, ["loading"])
            ]),
            default: __mf_21(() => [
              __mf_13(" 读取额度失败：" + __mf_6(errorMessage.value) + " ", 1)
            ]),
            _: 1
          }))
        : __mf_10("", true),
      __mf_12("section", _hoisted_12, [
        __mf_14(_component_VSheet, { class: "mq-card mq-metric" }, {
          default: __mf_21(() => [
            __mf_14(_component_VIcon, {
              icon: "mdi-account-multiple-outline",
              class: "mq-metric__icon"
            }),
            __mf_12("div", null, [
              _cache[7] || (_cache[7] = __mf_12("div", { class: "text-caption text-medium-emphasis" }, "账号数", -1)),
              __mf_12("strong", _hoisted_13, __mf_6(summary.value.accountCount), 1)
            ])
          ]),
          _: 1
        }),
        __mf_14(_component_VSheet, { class: "mq-card mq-metric" }, {
          default: __mf_21(() => [
            __mf_14(_component_VIcon, {
              icon: "mdi-gauge",
              class: "mq-metric__icon"
            }),
            __mf_12("div", null, [
              _cache[8] || (_cache[8] = __mf_12("div", { class: "text-caption text-medium-emphasis" }, "监控窗口", -1)),
              __mf_12("strong", _hoisted_14, __mf_6(summary.value.watchedCount), 1)
            ])
          ]),
          _: 1
        }),
        __mf_14(_component_VSheet, { class: "mq-card mq-metric" }, {
          default: __mf_21(() => [
            __mf_14(_component_VIcon, {
              icon: summary.value.lowCount ? 'mdi-alert-circle-outline' : 'mdi-check-circle-outline',
              color: summary.value.lowCount ? 'error' : 'success',
              class: "mq-metric__icon"
            }, null, 8, ["icon", "color"]),
            __mf_12("div", null, [
              _cache[9] || (_cache[9] = __mf_12("div", { class: "text-caption text-medium-emphasis" }, "低于阈值", -1)),
              __mf_12("strong", {
                class: __mf_4(["text-h6", summary.value.lowCount ? 'text-error' : 'text-success'])
              }, __mf_6(summary.value.lowCount), 3)
            ])
          ]),
          _: 1
        }),
        __mf_14(_component_VSheet, { class: "mq-card mq-metric" }, {
          default: __mf_21(() => [
            __mf_14(_component_VIcon, {
              icon: "mdi-battery-outline",
              class: "mq-metric__icon"
            }),
            __mf_12("div", null, [
              _cache[10] || (_cache[10] = __mf_12("div", { class: "text-caption text-medium-emphasis" }, "最低剩余", -1)),
              __mf_12("strong", _hoisted_15, __mf_6(summary.value.lowest === null ? '—' : `${summary.value.lowest}%`), 1)
            ])
          ]),
          _: 1
        })
      ]),
      (totalGroups.value.length)
        ? (__mf_17(), __mf_9(_component_VSheet, {
            key: 1,
            class: "mq-card pa-3",
            "aria-label": "合计剩余"
          }, {
            default: __mf_21(() => [
              (totalGroups.value.length > 1)
                ? (__mf_17(), __mf_11("h2", _hoisted_16, [
                    __mf_14(_component_VIcon, {
                      icon: "mdi-chart-donut",
                      size: "18"
                    }),
                    _cache[11] || (_cache[11] = __mf_13("合计剩余", -1))
                  ]))
                : __mf_10("", true),
              (__mf_17(true), __mf_11(__mf_7, null, __mf_18(totalGroups.value, (group) => {
                return (__mf_17(), __mf_11("div", {
                  key: group.unit,
                  class: "mq-total-row"
                }, [
                  __mf_12("span", _hoisted_17, __mf_6(group.unit), 1),
                  __mf_12("div", {
                    class: "mq-bar",
                    role: "progressbar",
                    "aria-label": `${group.unit} 合计剩余`,
                    "aria-valuenow": Math.min(100, Math.max(0, group.pct ?? 0)),
                    "aria-valuemin": "0",
                    "aria-valuemax": "100"
                  }, [
                    __mf_12("span", {
                      class: __mf_4(group.low ? 'is-low' : (group.pct ?? 0) <= 50 ? 'is-warn' : ''),
                      style: __mf_5({ width: `${Math.min(100, Math.max(0, group.pct ?? 0))}%` })
                    }, null, 6),
                    (snapshot.value.threshold?.value != null && (snapshot.value.threshold.mode !== 'absolute' || group.limit > 0))
                      ? (__mf_17(), __mf_11("i", {
                          key: 0,
                          class: "mq-threshold",
                          style: __mf_5({ left: `${Math.min(100, Math.max(0, snapshot.value.threshold.mode === 'absolute' ? Number(snapshot.value.threshold.value) / group.limit * 100 : Number(snapshot.value.threshold.value)))}%` }),
                          title: thresholdText.value,
                          "aria-hidden": "true"
                        }, null, 12, _hoisted_19))
                      : __mf_10("", true)
                  ], 8, _hoisted_18),
                  __mf_12("span", _hoisted_20, "剩余 " + __mf_6(__mf_3(formatAmount)(group.remaining)) + " / " + __mf_6(__mf_3(formatAmount)(group.limit)), 1),
                  __mf_12("strong", _hoisted_21, __mf_6(__mf_3(formatPercent)(group.pct)), 1)
                ]))
              }), 128))
            ]),
            _: 1
          }))
        : __mf_10("", true),
      __mf_14(_component_VSheet, { class: "mq-card pa-3" }, {
        default: __mf_21(() => [
          __mf_12("h2", _hoisted_22, [
            __mf_14(_component_VIcon, {
              icon: "mdi-account-multiple-outline",
              size: "18"
            }),
            _cache[12] || (_cache[12] = __mf_13("账号", -1))
          ]),
          (!accounts.value.length && !loading.value)
            ? (__mf_17(), __mf_11("div", _hoisted_23, [
                __mf_14(_component_VIcon, {
                  icon: "mdi-gauge-empty",
                  size: "48"
                }),
                _cache[14] || (_cache[14] = __mf_12("p", null, "没有读取到账号额度，请检查网关地址与 API Key。", -1)),
                __mf_14(_component_VBtn, {
                  size: "small",
                  variant: "tonal",
                  color: "primary",
                  "prepend-icon": "mdi-refresh",
                  loading: refreshing.value,
                  onClick: refresh
                }, {
                  default: __mf_21(() => [...(_cache[13] || (_cache[13] = [
                    __mf_13("立即巡检", -1)
                  ]))]),
                  _: 1
                }, 8, ["loading"])
              ]))
            : __mf_10("", true),
          (__mf_17(true), __mf_11(__mf_7, null, __mf_18(accounts.value, (account) => {
            return (__mf_17(), __mf_11("section", {
              key: account.key,
              class: __mf_4(["mq-account", { 'is-expanded': isExpanded(account.key), 'has-low': countLow(account) }])
            }, [
              __mf_12("button", {
                type: "button",
                class: "mq-card__toggle",
                "aria-expanded": isExpanded(account.key),
                onClick: $event => (toggleAccount(account.key))
              }, [
                __mf_12("span", _hoisted_25, [
                  __mf_14(_component_VIcon, {
                    icon: isExpanded(account.key) ? 'mdi-chevron-up' : 'mdi-chevron-down',
                    size: "20"
                  }, null, 8, ["icon"]),
                  __mf_12("strong", null, __mf_6(account.display_name), 1),
                  (account.provider)
                    ? (__mf_17(), __mf_9(_component_VChip, {
                        key: 0,
                        size: "small",
                        variant: "tonal"
                      }, {
                        default: __mf_21(() => [
                          __mf_13(__mf_6(account.provider), 1)
                        ]),
                        _: 2
                      }, 1024))
                    : __mf_10("", true),
                  (account.plan)
                    ? (__mf_17(), __mf_9(_component_VChip, {
                        key: 1,
                        size: "small",
                        variant: "tonal"
                      }, {
                        default: __mf_21(() => [
                          __mf_13(__mf_6(account.plan), 1)
                        ]),
                        _: 2
                      }, 1024))
                    : __mf_10("", true),
                  (account.last)
                    ? (__mf_17(), __mf_9(_component_VChip, {
                        key: 2,
                        class: "mq-primary",
                        size: "small",
                        variant: "tonal",
                        color: "primary"
                      }, {
                        default: __mf_21(() => [...(_cache[15] || (_cache[15] = [
                          __mf_13("当前账号", -1)
                        ]))]),
                        _: 1
                      }))
                    : __mf_10("", true),
                  (!account.watched)
                    ? (__mf_17(), __mf_9(_component_VChip, {
                        key: 3,
                        size: "small",
                        variant: "outlined"
                      }, {
                        default: __mf_21(() => [...(_cache[16] || (_cache[16] = [
                          __mf_13("未监控", -1)
                        ]))]),
                        _: 1
                      }))
                    : __mf_10("", true),
                  (countLow(account))
                    ? (__mf_17(), __mf_9(_component_VChip, {
                        key: 4,
                        size: "small",
                        color: "error",
                        variant: "tonal"
                      }, {
                        default: __mf_21(() => [
                          __mf_13(__mf_6(countLow(account)) + " 项低于阈值", 1)
                        ]),
                        _: 2
                      }, 1024))
                    : __mf_10("", true)
                ]),
                __mf_12("span", _hoisted_26, [
                  __mf_12("span", _hoisted_27, __mf_6(countWatched(account)) + " / " + __mf_6(account.windows.length) + " 个窗口监控中", 1),
                  (accountLowest(account) !== null)
                    ? (__mf_17(), __mf_11("span", _hoisted_28, "最低剩余 " + __mf_6(accountLowest(account)) + "%", 1))
                    : __mf_10("", true),
                  (accountLowest(account) !== null)
                    ? (__mf_17(), __mf_11("span", _hoisted_29, [
                        __mf_12("span", {
                          class: __mf_4(countLow(account) ? 'is-low' : accountLowest(account) <= 50 ? 'is-warn' : ''),
                          style: __mf_5({ width: `${Math.min(100, Math.max(0, accountLowest(account)))}%` })
                        }, null, 6)
                      ]))
                    : __mf_10("", true)
                ])
              ], 8, _hoisted_24),
              __mf_22(__mf_12("div", _hoisted_30, [
                (account.balance)
                  ? (__mf_17(), __mf_11("div", _hoisted_31, [
                      __mf_14(_component_VIcon, {
                        icon: "mdi-wallet-outline",
                        size: "20"
                      }),
                      __mf_13("余额 " + __mf_6(balanceText(account.balance)), 1)
                    ]))
                  : __mf_10("", true),
                (account.windows.length)
                  ? (__mf_17(true), __mf_11(__mf_7, { key: 1 }, __mf_18(account.windows, (window) => {
                      return (__mf_17(), __mf_11("div", {
                        key: window.name,
                        class: __mf_4(["mq-win", { 'is-low': window.low, 'is-warn': !window.low && (window.remaining ?? 100) <= 50 }])
                      }, [
                        __mf_12("div", _hoisted_32, [
                          __mf_14(_component_VIcon, {
                            icon: window.low ? 'mdi-alert-circle-outline' : 'mdi-battery-outline',
                            size: "20",
                            color: window.low ? 'error' : undefined
                          }, null, 8, ["icon", "color"]),
                          __mf_12("span", _hoisted_33, __mf_6(window.name), 1),
                          (window.watched)
                            ? (__mf_17(), __mf_9(_component_VChip, {
                                key: 0,
                                size: "small",
                                variant: "tonal"
                              }, {
                                default: __mf_21(() => [...(_cache[17] || (_cache[17] = [
                                  __mf_13("监控中", -1)
                                ]))]),
                                _: 1
                              }))
                            : __mf_10("", true),
                          (window.low)
                            ? (__mf_17(), __mf_9(_component_VChip, {
                                key: 1,
                                size: "small",
                                color: "error",
                                variant: "tonal"
                              }, {
                                default: __mf_21(() => [...(_cache[18] || (_cache[18] = [
                                  __mf_13("低于阈值", -1)
                                ]))]),
                                _: 1
                              }))
                            : __mf_10("", true)
                        ]),
                        __mf_12("div", _hoisted_34, [
                          (window.limit !== null && window.limit !== undefined)
                            ? (__mf_17(), __mf_11("span", _hoisted_35, [
                                __mf_13(__mf_6(__mf_3(formatAmount)(window.remaining_amount)) + " / " + __mf_6(__mf_3(formatAmount)(window.limit)), 1),
                                (window.unit)
                                  ? (__mf_17(), __mf_11("span", _hoisted_36, __mf_6(window.unit), 1))
                                  : __mf_10("", true)
                              ]))
                            : (__mf_17(), __mf_11("span", _hoisted_37, "已用 " + __mf_6(__mf_3(formatAmount)(window.amount)), 1)),
                          __mf_12("strong", _hoisted_38, __mf_6(__mf_3(formatPercent)(window.remaining)), 1)
                        ]),
                        __mf_12("div", {
                          class: "mq-bar",
                          role: "progressbar",
                          "aria-label": `${window.name} 剩余额度`,
                          "aria-valuenow": Math.min(100, Math.max(0, window.remaining ?? 0)),
                          "aria-valuemin": "0",
                          "aria-valuemax": "100"
                        }, [
                          __mf_12("span", {
                            class: __mf_4(barClass(window)),
                            style: __mf_5({ width: `${Math.min(100, Math.max(0, window.remaining ?? 0))}%` })
                          }, null, 6)
                        ], 8, _hoisted_39),
                        (window.resets_at || window.runs_out_at)
                          ? (__mf_17(), __mf_11("div", _hoisted_40, [
                              (window.resets_at)
                                ? (__mf_17(), __mf_11("span", _hoisted_41, "重置 " + __mf_6(__mf_3(formatTime)(window.resets_at)), 1))
                                : __mf_10("", true),
                              (window.runs_out_at)
                                ? (__mf_17(), __mf_11("span", _hoisted_42, "预计用尽 " + __mf_6(__mf_3(formatTime)(window.runs_out_at)), 1))
                                : __mf_10("", true)
                            ]))
                          : __mf_10("", true)
                      ], 2))
                    }), 128))
                  : __mf_10("", true)
              ], 512), [
                [__mf_1, isExpanded(account.key)]
              ])
            ], 2))
          }), 128))
        ]),
        _: 1
      })
    ])
  ]))
}
}

};
const Page = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-feb490d2"]]);

export { Page as default };
