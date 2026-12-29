const __mfPromiseGlobalKey = "__mf_init__virtual:mf:__mfe_internal__MagpieQuota__mf_owner__120463212132313__mf_v__runtimeInit__mf_v__.js__";
let __mfPromiseState = globalThis[__mfPromiseGlobalKey];
if (!__mfPromiseState) {
  let initResolve, initReject;
  const initPromise = new Promise((re, rj) => {
    initResolve = re;
    initReject = rj;
  });
  __mfPromiseState = globalThis[__mfPromiseGlobalKey] = {
    initPromise,
    initResolve,
    initReject,
  };
  
}
const initPromise = __mfPromiseState.initPromise;

    
const __mfCacheGlobalKey = "__mf_module_cache__";
globalThis[__mfCacheGlobalKey] ||= { share: {}, remote: {} };
globalThis[__mfCacheGlobalKey].share ||= {};
globalThis[__mfCacheGlobalKey].remote ||= {};
const __mfModuleCache = globalThis[__mfCacheGlobalKey];
const __mfTrackPendingShareLoad = (promise) => {
  const pendingShareLoads = (__mfModuleCache.pendingShareLoads ||= []);
  pendingShareLoads.push(promise);
  const cleanup = () => {
    const index = pendingShareLoads.indexOf(promise);
    if (index !== -1) pendingShareLoads.splice(index, 1);
  };
  void promise.then(cleanup, cleanup);
  return promise;
};
for (const __mfShareKey of Object.keys(__mfModuleCache.share)) {
  if (__mfShareKey.startsWith("default:")) {
    const __mfLegacyShareKey = __mfShareKey.slice("default:".length);
    if (__mfModuleCache.share[__mfLegacyShareKey] === undefined) {
      __mfModuleCache.share[__mfLegacyShareKey] = __mfModuleCache.share[__mfShareKey];
    }
  } else if (!__mfShareKey.includes(":")) {
    const __mfDefaultShareKey = "default:" + __mfShareKey;
    if (__mfModuleCache.share[__mfDefaultShareKey] === undefined) {
      __mfModuleCache.share[__mfDefaultShareKey] = __mfModuleCache.share[__mfShareKey];
    }
  }
}
          const __mfReadSharedCache = (cache, descriptor) => {
            const value = cache[descriptor.canonical];
            if (value !== undefined) return value;
            const aliases = descriptor.aliases || [];
            for (const alias of aliases) {
              if (!Object.prototype.hasOwnProperty.call(cache, alias)) continue;
              const aliasValue = cache[alias];
              if (aliasValue !== undefined) {
                cache[descriptor.canonical] = aliasValue;
                return aliasValue;
              }
            }
            return undefined;
          };
          const __mfSharedCacheListenersKey = Symbol.for("module-federation.shared-cache-listeners");
          const __mfGetSharedCacheListeners = (cache) => {
            let listeners = cache[__mfSharedCacheListenersKey];
            if (listeners === undefined) {
              listeners = Object.create(null);
              Object.defineProperty(cache, __mfSharedCacheListenersKey, {
                value: listeners,
                enumerable: false,
                configurable: false,
                writable: false
              });
            }
            return listeners;
          };
          const __mfSubscribeSharedCache = (cache, descriptor, listener) => {
            const listeners = __mfGetSharedCacheListeners(cache);
            (listeners[descriptor.canonical] ||= new Set()).add(listener);
          };
    let __mf_0;
    let __mf_1;
    let __mf_2;
    let __mf_3;
    let __mf_4;
    let __mf_5;
    let __mf_6;
    let __mf_7;
    let __mf_8;
    let __mf_9;
    let __mf_10;
    let __mf_11;
    let __mf_12;
    let __mf_13;
    let __mf_14;
    let __mf_15;
    let __mf_16;
    let __mf_17;
    let __mf_18;
    let __mf_19;
    let __mf_20;
    let __mf_21;
    let __mf_22;
    const __mfApplyHostProvidedExports = (exportModule) => {
      __mf_0 = exportModule["createApp"];
      __mf_1 = exportModule["vShow"];
      __mf_2 = exportModule["ref"];
      __mf_3 = exportModule["unref"];
      __mf_4 = exportModule["normalizeClass"];
      __mf_5 = exportModule["normalizeStyle"];
      __mf_6 = exportModule["toDisplayString"];
      __mf_7 = exportModule["Fragment"];
      __mf_8 = exportModule["computed"];
      __mf_9 = exportModule["createBlock"];
      __mf_10 = exportModule["createCommentVNode"];
      __mf_11 = exportModule["createElementBlock"];
      __mf_12 = exportModule["createElementVNode"];
      __mf_13 = exportModule["createTextVNode"];
      __mf_14 = exportModule["createVNode"];
      __mf_15 = exportModule["onBeforeUnmount"];
      __mf_16 = exportModule["onMounted"];
      __mf_17 = exportModule["openBlock"];
      __mf_18 = exportModule["renderList"];
      __mf_19 = exportModule["resolveComponent"];
      __mf_20 = exportModule["resolveDynamicComponent"];
      __mf_21 = exportModule["withCtx"];
      __mf_22 = exportModule["withDirectives"];
      exportModule.default ?? exportModule;
    };
    let exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48","aliases":["vue@3.5.48"]});
    if (exportModule === undefined) {
      __mfSubscribeSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48"}, (mod) => {
        exportModule = mod;
        __mfPromiseState.missingShares?.delete("vue");
        __mfApplyHostProvidedExports(mod);
      });
      __mfTrackPendingShareLoad(initPromise.then(() => {
        exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48","aliases":["vue@3.5.48"]});
        // A share init() left to its dynamic import is normally bridged before that import runs;
        // bridge it here when this wrapper is reached another way.
        if (exportModule === undefined && typeof __mfPromiseState.loadLazyShares === "function") {
          return __mfPromiseState.loadLazyShares(["vue"]).then(() => {
            exportModule = __mfReadSharedCache(__mfModuleCache.share, {"canonical":"default:vue@3.5.48","aliases":["vue@3.5.48"]});
          });
        }
      }).then(() => {
        if (exportModule === undefined) {
          // get() can miss this rejection, since a settled load leaves pendingShareLoads. Keep the name for it.
          (__mfPromiseState.missingShares ||= new Set()).add("vue");
          throw new Error("[Module Federation] Shared module vue was imported before federation bootstrap finished.");
        }
        __mfApplyHostProvidedExports(exportModule);
      }));
    } else {
      __mfApplyHostProvidedExports(exportModule);
    }

// 联邦组件共用的响应处理工具。

/** 解包 MoviePilot 标准响应外壳，插件自定义结构原样返回。 */
function unwrapResponse(response) {
  if (
    response &&
    typeof response === 'object' &&
    !Array.isArray(response) &&
    Object.prototype.hasOwnProperty.call(response, 'success') &&
    Object.prototype.hasOwnProperty.call(response, 'data') &&
    Object.prototype.hasOwnProperty.call(response, 'message')
  ) {
    return response.data
  }
  return response
}

/** 把接口时间转成本地时间文本，解析失败时保留原文。 */
function formatTime(value) {
  if (!value) return '—'
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value)
  const pad = number => String(number).padStart(2, '0');
  return `${date.getMonth() + 1}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

/** 把后端返回的错误摘要（类型与状态码）拼成一行文本。 */
function errorText(error) {
  if (!error) return ''
  const status = error.status ? `（HTTP ${error.status}）` : '';
  return `${error.type || '未知错误'}${status}`
}

/** 格式化额度绝对值，兼顾大数字的紧凑展示。 */
function formatAmount(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—'
  const number = Number(value);
  if (number >= 1e6) return `${(number / 1e6).toFixed(1).replace(/\.0$/, '')}M`
  if (number >= 1e4) return Math.round(number).toLocaleString('en-US')
  return number.toFixed(2).replace(/\.00$/, '').replace(/(\.\d)0$/, '')
}

/** 格式化剩余百分比。 */
function formatPercent(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—'
  return `${Number(value).toFixed(1).replace(/\.0$/, '')}%`
}

const _export_sfc = (sfc, props) => {
  const target = sfc.__vccOpts || sfc;
  for (const [key, val] of props) {
    target[key] = val;
  }
  return target;
};

export { __mf_22 as A, __mf_1 as B, __mf_0 as _, _export_sfc as a, __mf_2 as b, __mf_8 as c, __mf_19 as d, errorText as e, __mf_16 as f, __mf_17 as g, __mf_11 as h, __mf_12 as i, __mf_14 as j, __mf_21 as k, __mf_13 as l, __mf_6 as m, __mf_9 as n, __mf_10 as o, __mf_20 as p, formatTime as q, __mf_15 as r, __mf_3 as s, __mf_4 as t, unwrapResponse as u, __mf_7 as v, __mf_18 as w, __mf_5 as x, formatAmount as y, formatPercent as z };
