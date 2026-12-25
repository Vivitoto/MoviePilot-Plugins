// 联邦组件共用的响应处理工具。

/** 解包 MoviePilot 标准响应外壳，插件自定义结构原样返回。 */
export function unwrapResponse(response) {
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
export function formatTime(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  const pad = number => String(number).padStart(2, '0')
  return `${date.getMonth() + 1}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

/** 把后端返回的错误摘要（类型与状态码）拼成一行文本。 */
export function errorText(error) {
  if (!error) return ''
  const status = error.status ? `（HTTP ${error.status}）` : ''
  return `${error.type || '未知错误'}${status}`
}

/** 格式化额度绝对值，兼顾大数字的紧凑展示。 */
export function formatAmount(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—'
  const number = Number(value)
  if (number >= 1e6) return `${(number / 1e6).toFixed(1).replace(/\.0$/, '')}M`
  if (number >= 1e4) return Math.round(number).toLocaleString('en-US')
  return number.toFixed(2).replace(/\.00$/, '').replace(/(\.\d)0$/, '')
}

/** 格式化剩余百分比。 */
export function formatPercent(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '—'
  return `${Number(value).toFixed(1).replace(/\.0$/, '')}%`
}
