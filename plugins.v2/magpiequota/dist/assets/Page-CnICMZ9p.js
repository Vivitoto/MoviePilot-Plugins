import { a as _export_sfc, b as __mf_2, c as __mf_8, e as errorText, q as formatTime, f as __mf_16, r as __mf_15, d as __mf_19, g as __mf_17, h as __mf_11, i as __mf_12, j as __mf_14, n as __mf_9, k as __mf_21, l as __mf_13, m as __mf_6, o as __mf_10, s as __mf_3, t as __mf_4, v as __mf_7, w as __mf_18, x as __mf_5, y as formatAmount, z as formatPercent, A as __mf_22, B as __mf_1, u as unwrapResponse } from './_plugin-vue_export-helper-DknqZlSR.js';

/* 来源（provider）官方图标，取自 Magpie 网关仓库 internal/gui/assets/icons */
const ICONS = {
  workbuddy: "<svg xmlns=\"http://www.w3.org/2000/svg\" xmlns:xlink=\"http://www.w3.org/1999/xlink\" viewBox=\"0 0 64 64\"><defs><linearGradient id=\"gradient_0\" gradientTransform=\"matrix(3.91889e-15 64 -64.0003 3.91887e-15 32.0002 -1.95943e-15)\" gradientUnits=\"userSpaceOnUse\" x1=\"0\" y1=\"0\" x2=\"1\" y2=\"0\"><stop offset=\"0\" stop-color=\"#0EC7A8\"/><stop offset=\"1\" stop-color=\"#00C885\"/></linearGradient></defs><rect fill=\"url(#gradient_0)\" width=\"64.0003\" height=\"64\" rx=\"13.8106\" ry=\"13.8106\"/><clipPath id=\"clip_1\"><rect width=\"64.0003\" height=\"64\" rx=\"13.8106\" ry=\"13.8106\"/></clipPath><g clip-path=\"url(#clip_1)\"><defs><radialGradient id=\"glow_0\"><stop offset=\"0.000\" stop-color=\"#FFE255\" stop-opacity=\"0.490\"/><stop offset=\"0.071\" stop-color=\"#FFE255\" stop-opacity=\"0.490\"/><stop offset=\"0.143\" stop-color=\"#FFE255\" stop-opacity=\"0.490\"/><stop offset=\"0.214\" stop-color=\"#FFE255\" stop-opacity=\"0.489\"/><stop offset=\"0.286\" stop-color=\"#FFE255\" stop-opacity=\"0.485\"/><stop offset=\"0.357\" stop-color=\"#FFE255\" stop-opacity=\"0.472\"/><stop offset=\"0.429\" stop-color=\"#FFE255\" stop-opacity=\"0.439\"/><stop offset=\"0.500\" stop-color=\"#FFE255\" stop-opacity=\"0.375\"/><stop offset=\"0.571\" stop-color=\"#FFE255\" stop-opacity=\"0.280\"/><stop offset=\"0.643\" stop-color=\"#FFE255\" stop-opacity=\"0.176\"/><stop offset=\"0.714\" stop-color=\"#FFE255\" stop-opacity=\"0.090\"/><stop offset=\"0.786\" stop-color=\"#FFE255\" stop-opacity=\"0.036\"/><stop offset=\"0.857\" stop-color=\"#FFE255\" stop-opacity=\"0.011\"/><stop offset=\"0.929\" stop-color=\"#FFE255\" stop-opacity=\"0.003\"/><stop offset=\"1.000\" stop-color=\"#FFE255\" stop-opacity=\"0.001\"/></radialGradient></defs><circle fill=\"url(#glow_0)\" cx=\"53.3453\" cy=\"69.7898\" r=\"33.7934\"/><defs><linearGradient id=\"gradient_1\" gradientTransform=\"matrix(4.35136e-15 60.044 78.3872 0 39.1936 -2.86512e-06)\" gradientUnits=\"userSpaceOnUse\" x1=\"0\" y1=\"0\" x2=\"1\" y2=\"0\"><stop offset=\"0\" stop-color=\"#FFF\" stop-opacity=\"0.8\"/><stop offset=\"0.4377\" stop-color=\"#FFF\"/><stop offset=\"1\" stop-color=\"#FFF\"/></linearGradient></defs><path fill=\"url(#gradient_1)\" fill-opacity=\"1\" transform=\"matrix(0.866025 -0.5 0.5 0.866025 -7.25994 37.2434)\" d=\"M10.4632 2.7569C11.0168 1.0854 11.4183 0.4342 12.0804 0.1628C12.482 0 13.4155 0.1302 14.4249 0.4884C16.9539 1.411 21.7513 4.6672 26.755 8.8677L27.276 9.3018L29.1971 8.9111C32.3882 8.2598 34.3961 8.0211 37.9128 7.9017C41.5815 7.7714 45.4237 8.1405 49.4831 9.0196L50.7856 9.3018L52.3051 8.0645C57.7647 3.6035 62.4102 0.6729 64.798 0.1845C65.6229 0.0109 65.6663 0.0109 66.0788 0.2171C66.7517 0.5427 67.1642 1.1939 67.6418 2.6918C68.7597 6.1867 69.4978 12.4712 69.3675 17.3989L69.3133 19.3092L70.1056 20.5031C70.8654 21.6645 71.9833 23.7918 72.3741 24.8121C72.5477 25.2788 72.5912 25.3114 73.0145 25.3765C74.9248 25.6696 76.694 27.7644 77.5731 30.7926C78.3655 33.517 78.3872 37.4027 77.6382 40.203C77.508 40.648 77.1498 41.5597 76.835 42.211C75.7171 44.4903 74.0022 45.8362 72.1896 45.8471C71.8205 45.847 71.7771 45.8796 71.3864 46.5743C70.0538 48.9871 68.2229 51.1078 65.931 52.9197L65.931 18.983L12.3947 18.983L12.3947 53.6887C12.3876 53.6834 12.3806 53.6781 12.3735 53.6727C9.8011 51.7407 7.2938 48.8536 6.165 46.5308C5.872 45.9122 5.8069 45.847 5.3727 45.7385C3.0608 45.1632 1.1397 42.4932 0.3473 38.7703C0.0326 37.2833 0 34.0597 0.2822 32.5075C0.9551 28.8823 2.7352 26.2882 5.0905 25.4851C5.6983 25.2788 5.72 25.268 6.0456 24.5191C6.5775 23.2926 7.5001 21.5559 8.1947 20.4922L8.8351 19.4937L8.8677 15.8793C8.9328 10.257 9.4755 5.8177 10.4632 2.7569ZM12.5027 53.7693C16.8022 56.9564 22.7683 58.8585 31.0748 59.6967C34.5807 60.044 42.7971 60.0114 46.4874 59.6207C53.3471 58.9152 59.0672 57.2654 63.1482 54.8341C63.7166 54.4938 64.2642 54.1388 64.7905 53.7693L12.5027 53.7693Z\" fill-rule=\"evenodd\"/><path fill=\"#FFF\" transform=\"matrix(0.866025 -0.5 0.5 0.866025 29.5937 50.1354)\" d=\"M6.4145 3.2072L6.4145 10.1152Q6.4145 11.4436 5.4751 12.383Q4.5357 13.3224 3.2072 13.3224L3.2072 13.3224Q1.8788 13.3224 0.9394 12.383Q0 11.4436 0 10.1152L0 3.2072Q0 1.8788 0.9394 0.9394Q1.8788 0 3.2072 0L3.2072 0Q4.5357 0 5.4751 0.9394Q6.4145 1.8788 6.4145 3.2072Z\"/><path fill=\"#FFF\" transform=\"matrix(0.866025 -0.5 0.5 0.866025 46.9001 40.1434)\" d=\"M6.4145 3.2072L6.4145 10.1152Q6.4145 11.4436 5.4751 12.383Q4.5357 13.3224 3.2072 13.3224L3.2072 13.3224Q1.8788 13.3224 0.9394 12.383Q0 11.4436 0 10.1152L0 3.2072Q0 1.8788 0.9394 0.9394Q1.8788 0 3.2072 0L3.2072 0Q4.5357 0 5.4751 0.9394Q6.4145 1.8788 6.4145 3.2072Z\"/></g></svg>",
  trae: "<svg fill=\"currentColor\" fill-rule=\"evenodd\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M24 20.541H3.428v-3.426H0V3.4h24V20.54zM3.428 17.115h17.144V6.827H3.428v10.288zm8.573-5.196l-2.425 2.424-2.424-2.424 2.424-2.424 2.425 2.424zm6.857-.001l-2.424 2.423-2.425-2.423 2.425-2.425 2.424 2.425z\"></path></svg>",
  claude: "<svg viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M4.709 15.955l4.72-2.647.08-.23-.08-.128H9.2l-.79-.048-2.698-.073-2.339-.097-2.266-.122-.571-.121L0 11.784l.055-.352.48-.321.686.06 1.52.103 2.278.158 1.652.097 2.449.255h.389l.055-.157-.134-.098-.103-.097-2.358-1.596-2.552-1.688-1.336-.972-.724-.491-.364-.462-.158-1.008.656-.722.881.06.225.061.893.686 1.908 1.476 2.491 1.833.365.304.145-.103.019-.073-.164-.274-1.355-2.446-1.446-2.49-.644-1.032-.17-.619a2.97 2.97 0 01-.104-.729L6.283.134 6.696 0l.996.134.42.364.62 1.414 1.002 2.229 1.555 3.03.456.898.243.832.091.255h.158V9.01l.128-1.706.237-2.095.23-2.695.08-.76.376-.91.747-.492.584.28.48.685-.067.444-.286 1.851-.559 2.903-.364 1.942h.212l.243-.242.985-1.306 1.652-2.064.73-.82.85-.904.547-.431h1.033l.76 1.129-.34 1.166-1.064 1.347-.881 1.142-1.264 1.7-.79 1.36.073.11.188-.02 2.856-.606 1.543-.28 1.841-.315.833.388.091.395-.328.807-1.969.486-2.309.462-3.439.813-.042.03.049.061 1.549.146.662.036h1.622l3.02.225.79.522.474.638-.079.485-1.215.62-1.64-.389-3.829-.91-1.312-.329h-.182v.11l1.093 1.068 2.006 1.81 2.509 2.33.127.578-.322.455-.34-.049-2.205-1.657-.851-.747-1.926-1.62h-.128v.17l.444.649 2.345 3.521.122 1.08-.17.353-.608.213-.668-.122-1.374-1.925-1.415-2.167-1.143-1.943-.14.08-.674 7.254-.316.37-.729.28-.607-.461-.322-.747.322-1.476.389-1.924.315-1.53.286-1.9.17-.632-.012-.042-.14.018-1.434 1.967-2.18 2.945-1.726 1.845-.414.164-.717-.37.067-.662.401-.589 2.388-3.036 1.44-1.882.93-1.086-.006-.158h-.055L4.132 18.56l-1.13.146-.487-.456.061-.746.231-.243 1.908-1.312-.006.006z\" fill=\"#D97757\" fill-rule=\"nonzero\"></path></svg>",
  claudecode: "<svg viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path clip-rule=\"evenodd\" d=\"M20.998 10.949H24v3.102h-3v3.028h-1.487V20H18v-2.921h-1.487V20H15v-2.921H9V20H7.488v-2.921H6V20H4.487v-2.921H3V14.05H0V10.95h3V5h17.998v5.949zM6 10.949h1.488V8.102H6v2.847zm10.51 0H18V8.102h-1.49v2.847z\" fill=\"#D97757\" fill-rule=\"evenodd\"></path></svg>",
  codex: "<svg viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M19.503 0H4.496A4.496 4.496 0 000 4.496v15.007A4.496 4.496 0 004.496 24h15.007A4.496 4.496 0 0024 19.503V4.496A4.496 4.496 0 0019.503 0z\" fill=\"#fff\"></path><path d=\"M9.064 3.344a4.578 4.578 0 012.285-.312c1 .115 1.891.54 2.673 1.275.01.01.024.017.037.021a.09.09 0 00.043 0 4.55 4.55 0 013.046.275l.047.022.116.057a4.581 4.581 0 012.188 2.399c.209.51.313 1.041.315 1.595a4.24 4.24 0 01-.134 1.223.123.123 0 00.03.115c.594.607.988 1.33 1.183 2.17.289 1.425-.007 2.71-.887 3.854l-.136.166a4.548 4.548 0 01-2.201 1.388.123.123 0 00-.081.076c-.191.551-.383 1.023-.74 1.494-.9 1.187-2.222 1.846-3.711 1.838-1.187-.006-2.239-.44-3.157-1.302a.107.107 0 00-.105-.024c-.388.125-.78.143-1.204.138a4.441 4.441 0 01-1.945-.466 4.544 4.544 0 01-1.61-1.335c-.152-.202-.303-.392-.414-.617a5.81 5.81 0 01-.37-.961 4.582 4.582 0 01-.014-2.298.124.124 0 00.006-.056.085.085 0 00-.027-.048 4.467 4.467 0 01-1.034-1.651 3.896 3.896 0 01-.251-1.192 5.189 5.189 0 01.141-1.6c.337-1.112.982-1.985 1.933-2.618.212-.141.413-.251.601-.33.215-.089.43-.164.646-.227a.098.098 0 00.065-.066 4.51 4.51 0 01.829-1.615 4.535 4.535 0 011.837-1.388zm3.482 10.565a.637.637 0 000 1.272h3.636a.637.637 0 100-1.272h-3.636zM8.462 9.23a.637.637 0 00-1.106.631l1.272 2.224-1.266 2.136a.636.636 0 101.095.649l1.454-2.455a.636.636 0 00.005-.64L8.462 9.23z\" fill=\"url(#lobe-icons-codex-_R_0_)\"></path><defs><linearGradient gradientUnits=\"userSpaceOnUse\" id=\"lobe-icons-codex-_R_0_\" x1=\"12\" x2=\"12\" y1=\"3\" y2=\"21\"><stop stop-color=\"#B1A7FF\"></stop><stop offset=\".5\" stop-color=\"#7A9DFF\"></stop><stop offset=\"1\" stop-color=\"#3941FF\"></stop></linearGradient></defs></svg>",
  copilot: "<svg viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M17.533 1.829A2.528 2.528 0 0015.11 0h-.737a2.531 2.531 0 00-2.484 2.087l-1.263 6.937.314-1.08a2.528 2.528 0 012.424-1.833h4.284l1.797.706 1.731-.706h-.505a2.528 2.528 0 01-2.423-1.829l-.715-2.453z\" fill=\"url(#lobe-icons-copilot-0-_R_0_)\" transform=\"translate(0 1)\"></path><path d=\"M6.726 20.16A2.528 2.528 0 009.152 22h1.566c1.37 0 2.49-1.1 2.525-2.48l.17-6.69-.357 1.228a2.528 2.528 0 01-2.423 1.83h-4.32l-1.54-.842-1.667.843h.497c1.124 0 2.113.75 2.426 1.84l.697 2.432z\" fill=\"url(#lobe-icons-copilot-1-_R_0_)\" transform=\"translate(0 1)\"></path><path d=\"M15 0H6.252c-2.5 0-4 3.331-5 6.662-1.184 3.947-2.734 9.225 1.75 9.225H6.78c1.13 0 2.12-.753 2.43-1.847.657-2.317 1.809-6.359 2.713-9.436.46-1.563.842-2.906 1.43-3.742A1.97 1.97 0 0115 0\" fill=\"url(#lobe-icons-copilot-2-_R_0_)\" transform=\"translate(0 1)\"></path><path d=\"M15 0H6.252c-2.5 0-4 3.331-5 6.662-1.184 3.947-2.734 9.225 1.75 9.225H6.78c1.13 0 2.12-.753 2.43-1.847.657-2.317 1.809-6.359 2.713-9.436.46-1.563.842-2.906 1.43-3.742A1.97 1.97 0 0115 0\" fill=\"url(#lobe-icons-copilot-3-_R_0_)\" transform=\"translate(0 1)\"></path><path d=\"M9 22h8.749c2.5 0 4-3.332 5-6.663 1.184-3.948 2.734-9.227-1.75-9.227H17.22c-1.129 0-2.12.754-2.43 1.848a1149.2 1149.2 0 01-2.713 9.437c-.46 1.564-.842 2.907-1.43 3.743A1.97 1.97 0 019 22\" fill=\"url(#lobe-icons-copilot-4-_R_0_)\" transform=\"translate(0 1)\"></path><path d=\"M9 22h8.749c2.5 0 4-3.332 5-6.663 1.184-3.948 2.734-9.227-1.75-9.227H17.22c-1.129 0-2.12.754-2.43 1.848a1149.2 1149.2 0 01-2.713 9.437c-.46 1.564-.842 2.907-1.43 3.743A1.97 1.97 0 019 22\" fill=\"url(#lobe-icons-copilot-5-_R_0_)\" transform=\"translate(0 1)\"></path><defs><radialGradient cx=\"85.44%\" cy=\"100.653%\" fx=\"85.44%\" fy=\"100.653%\" gradientTransform=\"scale(-.8553 -1) rotate(50.927 2.041 -1.946)\" id=\"lobe-icons-copilot-0-_R_0_\" r=\"105.116%\"><stop offset=\"9.6%\" stop-color=\"#00AEFF\"></stop><stop offset=\"77.3%\" stop-color=\"#2253CE\"></stop><stop offset=\"100%\" stop-color=\"#0736C4\"></stop></radialGradient><radialGradient cx=\"18.143%\" cy=\"32.928%\" fx=\"18.143%\" fy=\"32.928%\" gradientTransform=\"scale(.8897 1) rotate(52.069 .193 .352)\" id=\"lobe-icons-copilot-1-_R_0_\" r=\"95.612%\"><stop offset=\"0%\" stop-color=\"#FFB657\"></stop><stop offset=\"63.4%\" stop-color=\"#FF5F3D\"></stop><stop offset=\"92.3%\" stop-color=\"#C02B3C\"></stop></radialGradient><radialGradient cx=\"82.987%\" cy=\"-9.792%\" fx=\"82.987%\" fy=\"-9.792%\" gradientTransform=\"scale(-1 -.9441) rotate(-70.872 .142 1.17)\" id=\"lobe-icons-copilot-4-_R_0_\" r=\"140.622%\"><stop offset=\"6.6%\" stop-color=\"#8C48FF\"></stop><stop offset=\"50%\" stop-color=\"#F2598A\"></stop><stop offset=\"89.6%\" stop-color=\"#FFB152\"></stop></radialGradient><linearGradient id=\"lobe-icons-copilot-2-_R_0_\" x1=\"39.465%\" x2=\"46.884%\" y1=\"12.117%\" y2=\"103.774%\"><stop offset=\"15.6%\" stop-color=\"#0D91E1\"></stop><stop offset=\"48.7%\" stop-color=\"#52B471\"></stop><stop offset=\"65.2%\" stop-color=\"#98BD42\"></stop><stop offset=\"93.7%\" stop-color=\"#FFC800\"></stop></linearGradient><linearGradient id=\"lobe-icons-copilot-3-_R_0_\" x1=\"45.949%\" x2=\"50%\" y1=\"0%\" y2=\"100%\"><stop offset=\"0%\" stop-color=\"#3DCBFF\"></stop><stop offset=\"24.7%\" stop-color=\"#0588F7\" stop-opacity=\"0\"></stop></linearGradient><linearGradient id=\"lobe-icons-copilot-5-_R_0_\" x1=\"83.507%\" x2=\"83.453%\" y1=\"-6.106%\" y2=\"21.131%\"><stop offset=\"5.8%\" stop-color=\"#F8ADFA\"></stop><stop offset=\"70.8%\" stop-color=\"#A86EDD\" stop-opacity=\"0\"></stop></linearGradient></defs></svg>",
  cursor: "<svg fill=\"currentColor\" fill-rule=\"evenodd\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M22.106 5.68L12.5.135a.998.998 0 00-.998 0L1.893 5.68a.84.84 0 00-.419.726v11.186c0 .3.16.577.42.727l9.607 5.547a.999.999 0 00.998 0l9.608-5.547a.84.84 0 00.42-.727V6.407a.84.84 0 00-.42-.726zm-.603 1.176L12.228 22.92c-.063.108-.228.064-.228-.061V12.34a.59.59 0 00-.295-.51l-9.11-5.26c-.107-.062-.063-.228.062-.228h18.55c.264 0 .428.286.296.514z\"></path></svg>",
  gemini: "<svg viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z\" fill=\"#3186FF\"></path><path d=\"M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z\" fill=\"url(#lobe-icons-gemini-0-_R_0_)\"></path><path d=\"M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z\" fill=\"url(#lobe-icons-gemini-1-_R_0_)\"></path><path d=\"M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z\" fill=\"url(#lobe-icons-gemini-2-_R_0_)\"></path><defs><linearGradient gradientUnits=\"userSpaceOnUse\" id=\"lobe-icons-gemini-0-_R_0_\" x1=\"7\" x2=\"11\" y1=\"15.5\" y2=\"12\"><stop stop-color=\"#08B962\"></stop><stop offset=\"1\" stop-color=\"#08B962\" stop-opacity=\"0\"></stop></linearGradient><linearGradient gradientUnits=\"userSpaceOnUse\" id=\"lobe-icons-gemini-1-_R_0_\" x1=\"8\" x2=\"11.5\" y1=\"5.5\" y2=\"11\"><stop stop-color=\"#F94543\"></stop><stop offset=\"1\" stop-color=\"#F94543\" stop-opacity=\"0\"></stop></linearGradient><linearGradient gradientUnits=\"userSpaceOnUse\" id=\"lobe-icons-gemini-2-_R_0_\" x1=\"3.5\" x2=\"17.5\" y1=\"13.5\" y2=\"12\"><stop stop-color=\"#FABC12\"></stop><stop offset=\".46\" stop-color=\"#FABC12\" stop-opacity=\"0\"></stop></linearGradient></defs></svg>",
  windsurf: "<svg fill=\"currentColor\" fill-rule=\"evenodd\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path clip-rule=\"evenodd\" d=\"M23.78 5.004h-.228a2.187 2.187 0 00-2.18 2.196v4.912c0 .98-.804 1.775-1.76 1.775a1.818 1.818 0 01-1.472-.773L13.168 5.95a2.197 2.197 0 00-1.81-.95c-1.134 0-2.154.972-2.154 2.173v4.94c0 .98-.797 1.775-1.76 1.775-.57 0-1.136-.289-1.472-.773L.408 5.098C.282 4.918 0 5.007 0 5.228v4.284c0 .216.066.426.188.604l5.475 7.889c.324.466.8.812 1.351.938 1.377.316 2.645-.754 2.645-2.117V11.89c0-.98.787-1.775 1.76-1.775h.002c.586 0 1.135.288 1.472.773l4.972 7.163a2.15 2.15 0 001.81.95c1.158 0 2.151-.973 2.151-2.173v-4.939c0-.98.787-1.775 1.76-1.775h.194c.122 0 .22-.1.22-.222V5.225a.221.221 0 00-.22-.222z\"></path></svg>",
  openai: "<svg fill=\"currentColor\" fill-rule=\"evenodd\" viewBox=\"0 0 24 24\" xmlns=\"http://www.w3.org/2000/svg\"><path d=\"M9.205 8.658v-2.26c0-.19.072-.333.238-.428l4.543-2.616c.619-.357 1.356-.523 2.117-.523 2.854 0 4.662 2.212 4.662 4.566 0 .167 0 .357-.024.547l-4.71-2.759a.797.797 0 00-.856 0l-5.97 3.473zm10.609 8.8V12.06c0-.333-.143-.57-.429-.737l-5.97-3.473 1.95-1.118a.433.433 0 01.476 0l4.543 2.617c1.309.76 2.189 2.378 2.189 3.948 0 1.808-1.07 3.473-2.76 4.163zM7.802 12.703l-1.95-1.142c-.167-.095-.239-.238-.239-.428V5.899c0-2.545 1.95-4.472 4.591-4.472 1 0 1.927.333 2.712.928L8.23 5.067c-.285.166-.428.404-.428.737v6.898zM12 15.128l-2.795-1.57v-3.33L12 8.658l2.795 1.57v3.33L12 15.128zm1.796 7.23c-1 0-1.927-.332-2.712-.927l4.686-2.712c.285-.166.428-.404.428-.737v-6.898l1.974 1.142c.167.095.238.238.238.428v5.233c0 2.545-1.974 4.472-4.614 4.472zm-5.637-5.303l-4.544-2.617c-1.308-.761-2.188-2.378-2.188-3.948A4.482 4.482 0 014.21 6.327v5.423c0 .333.143.571.428.738l5.947 3.449-1.95 1.118a.432.432 0 01-.476 0zm-.262 3.9c-2.688 0-4.662-2.021-4.662-4.519 0-.19.024-.38.047-.57l4.686 2.71c.286.167.571.167.856 0l5.97-3.448v2.26c0 .19-.07.333-.237.428l-4.543 2.616c-.619.357-1.356.523-2.117.523zm5.899 2.83a5.947 5.947 0 005.827-4.756C22.287 18.339 24 15.84 24 13.296c0-1.665-.713-3.282-1.998-4.448.119-.5.19-.999.19-1.498 0-3.401-2.759-5.947-5.946-5.947-.642 0-1.26.095-1.88.31A5.962 5.962 0 0010.205 0a5.947 5.947 0 00-5.827 4.757C1.713 5.447 0 7.945 0 10.49c0 1.666.713 3.283 1.998 4.448-.119.5-.19 1-.19 1.499 0 3.401 2.759 5.946 5.946 5.946.642 0 1.26-.095 1.88-.309a5.96 5.96 0 004.162 1.713z\"></path></svg>"
};

const ALIASES = {
  workbuddy: 'workbuddy',
  'work-buddy': 'workbuddy',
  'workbuddy.cn': 'workbuddy',
  trae: 'trae',
  'trae-cn': 'trae',
  traecn: 'trae',
  'trae.cn': 'trae',
  claude: 'claude',
  anthropic: 'claude',
  'claude-code': 'claudecode',
  claudecode: 'claudecode',
  codex: 'codex',
  openai: 'openai',
  chatgpt: 'openai',
  copilot: 'copilot',
  'github-copilot': 'copilot',
  githubcopilot: 'copilot',
  cursor: 'cursor',
  gemini: 'gemini',
  geminicli: 'gemini',
  'gemini-cli': 'gemini',
  windsurf: 'windsurf',
};

function providerIconName(provider) {
  const key = String(provider || '').toLowerCase().trim().replace(/\s+/g, '');
  if (!key) return ''
  if (ALIASES[key]) return ALIASES[key]
  return ICONS[key] ? key : ''
}

function providerIconSvg(provider) {
  const name = providerIconName(provider);
  return name ? ICONS[name] : ''
}

const LABELS = {
  workbuddy: 'WorkBuddy',
  trae: 'TRAE',
  'trae-cn': 'TRAE CN',
  claude: 'Claude',
  claudecode: 'Claude Code',
  codex: 'Codex',
  openai: 'OpenAI',
  copilot: 'Copilot',
  cursor: 'Cursor',
  gemini: 'Gemini',
  windsurf: 'Windsurf',
};

function providerLabel(provider) {
  const key = String(provider).trim();
  if (!key) return '其他'
  return LABELS[key] || LABELS[key.toLowerCase()] || key
}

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
const _hoisted_23 = { class: "text-caption text-medium-emphasis" };
const _hoisted_24 = {
  key: 0,
  class: "mq-empty text-medium-emphasis"
};
const _hoisted_25 = { class: "mq-groups" };
const _hoisted_26 = ["aria-expanded", "onClick"];
const _hoisted_27 = { class: "mq-group__identity" };
const _hoisted_28 = ["innerHTML"];
const _hoisted_29 = { class: "mq-card__meta" };
const _hoisted_30 = { class: "text-caption text-medium-emphasis" };
const _hoisted_31 = {
  key: 0,
  class: "text-caption"
};
const _hoisted_32 = {
  key: 1,
  class: "mq-bar mq-bar--mini",
  "aria-hidden": "true"
};
const _hoisted_33 = { class: "mq-group__body" };
const _hoisted_34 = ["aria-expanded", "onClick"];
const _hoisted_35 = { class: "mq-card__identity" };
const _hoisted_36 = { class: "mq-card__meta" };
const _hoisted_37 = { class: "text-caption text-medium-emphasis" };
const _hoisted_38 = {
  key: 0,
  class: "text-caption"
};
const _hoisted_39 = {
  key: 1,
  class: "mq-bar mq-bar--mini",
  "aria-hidden": "true"
};
const _hoisted_40 = { class: "mq-windows" };
const _hoisted_41 = {
  key: 0,
  class: "mq-balance"
};
const _hoisted_42 = { class: "mq-win__top" };
const _hoisted_43 = { class: "mq-win__name" };
const _hoisted_44 = { class: "mq-win__values" };
const _hoisted_45 = {
  key: 0,
  class: "text-medium-emphasis"
};
const _hoisted_46 = {
  key: 0,
  class: "ml-1"
};
const _hoisted_47 = {
  key: 1,
  class: "text-medium-emphasis"
};
const _hoisted_48 = { class: "text-h6" };
const _hoisted_49 = ["aria-label", "aria-valuenow"];
const _hoisted_50 = {
  key: 0,
  class: "mq-win__foot text-caption text-medium-emphasis"
};
const _hoisted_51 = { key: 0 };
const _hoisted_52 = { key: 1 };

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
// 账号按来源分组折叠，默认收起
const expandedGroups = __mf_2({});
function lowestOfAccounts(list) {
  const values = list.map(accountLowest).filter(value => value !== null);
  return values.length ? Math.min(...values) : null
}
const accountGroups = __mf_8(() => {
  const groups = new Map();
  for (const account of accounts.value) {
    const key = account.provider || '其他';
    if (!groups.has(key)) groups.set(key, { key, label: providerLabel(key), accounts: [], watchedCount: 0, lowCount: 0 });
    const group = groups.get(key);
    group.accounts.push(account);
    if (account.watched) group.watchedCount += 1;
    if (countLow(account) > 0) group.lowCount += 1;
  }
  return [...groups.values()].map(group => ({ ...group, lowest: lowestOfAccounts(group.accounts) }))
});
function isGroupExpanded(key) { return Boolean(expandedGroups.value[key]) }
function toggleGroup(key) {
  expandedGroups.value = { ...expandedGroups.value, [key]: !expandedGroups.value[key] };
}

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
        : __mf_10("", true)
    ]),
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
            _cache[12] || (_cache[12] = __mf_13("账号 ", -1)),
            __mf_12("span", _hoisted_23, __mf_6(accounts.value.length) + " 个", 1)
          ]),
          (!accounts.value.length && !loading.value)
            ? (__mf_17(), __mf_11("div", _hoisted_24, [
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
          __mf_12("div", _hoisted_25, [
            (__mf_17(true), __mf_11(__mf_7, null, __mf_18(accountGroups.value, (group) => {
              return (__mf_17(), __mf_11("section", {
                key: group.key,
                class: __mf_4(["mq-group", { 'is-expanded': isGroupExpanded(group.key), 'has-low': group.lowCount > 0 }])
              }, [
                __mf_12("button", {
                  type: "button",
                  class: "mq-group__toggle",
                  "aria-expanded": isGroupExpanded(group.key),
                  onClick: $event => (toggleGroup(group.key))
                }, [
                  __mf_12("span", _hoisted_27, [
                    __mf_14(_component_VIcon, {
                      icon: isGroupExpanded(group.key) ? 'mdi-chevron-up' : 'mdi-chevron-down',
                      size: "20"
                    }, null, 8, ["icon"]),
                    (__mf_3(providerIconSvg)(group.key))
                      ? (__mf_17(), __mf_11("span", {
                          key: 0,
                          class: "mq-group__icon",
                          "aria-hidden": "true",
                          innerHTML: __mf_3(providerIconSvg)(group.key)
                        }, null, 8, _hoisted_28))
                      : (__mf_17(), __mf_9(_component_VIcon, {
                          key: 1,
                          icon: "mdi-account-circle-outline",
                          size: "20"
                        })),
                    __mf_12("strong", null, __mf_6(group.label), 1),
                    __mf_14(_component_VChip, {
                      size: "small",
                      variant: "tonal"
                    }, {
                      default: __mf_21(() => [
                        __mf_13(__mf_6(group.accounts.length) + " 个账号", 1)
                      ]),
                      _: 2
                    }, 1024),
                    (group.lowCount)
                      ? (__mf_17(), __mf_9(_component_VChip, {
                          key: 2,
                          size: "small",
                          color: "error",
                          variant: "tonal"
                        }, {
                          default: __mf_21(() => [
                            __mf_13(__mf_6(group.lowCount) + " 个低于阈值", 1)
                          ]),
                          _: 2
                        }, 1024))
                      : __mf_10("", true)
                  ]),
                  __mf_12("span", _hoisted_29, [
                    __mf_12("span", _hoisted_30, __mf_6(group.watchedCount) + " / " + __mf_6(group.accounts.length) + " 个监控中", 1),
                    (group.lowest !== null)
                      ? (__mf_17(), __mf_11("span", _hoisted_31, "最低剩余 " + __mf_6(group.lowest) + "%", 1))
                      : __mf_10("", true),
                    (group.lowest !== null)
                      ? (__mf_17(), __mf_11("span", _hoisted_32, [
                          __mf_12("span", {
                            class: __mf_4(group.lowCount ? 'is-low' : group.lowest <= 50 ? 'is-warn' : ''),
                            style: __mf_5({ width: `${Math.min(100, Math.max(0, group.lowest))}%` })
                          }, null, 6)
                        ]))
                      : __mf_10("", true)
                  ])
                ], 8, _hoisted_26),
                __mf_22(__mf_12("div", _hoisted_33, [
                  (__mf_17(true), __mf_11(__mf_7, null, __mf_18(group.accounts, (account) => {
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
                        __mf_12("span", _hoisted_35, [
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
                        __mf_12("span", _hoisted_36, [
                          __mf_12("span", _hoisted_37, __mf_6(countWatched(account)) + " / " + __mf_6(account.windows.length) + " 个窗口监控中", 1),
                          (accountLowest(account) !== null)
                            ? (__mf_17(), __mf_11("span", _hoisted_38, "最低剩余 " + __mf_6(accountLowest(account)) + "%", 1))
                            : __mf_10("", true),
                          (accountLowest(account) !== null)
                            ? (__mf_17(), __mf_11("span", _hoisted_39, [
                                __mf_12("span", {
                                  class: __mf_4(countLow(account) ? 'is-low' : accountLowest(account) <= 50 ? 'is-warn' : ''),
                                  style: __mf_5({ width: `${Math.min(100, Math.max(0, accountLowest(account)))}%` })
                                }, null, 6)
                              ]))
                            : __mf_10("", true)
                        ])
                      ], 8, _hoisted_34),
                      __mf_22(__mf_12("div", _hoisted_40, [
                        (account.balance)
                          ? (__mf_17(), __mf_11("div", _hoisted_41, [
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
                                __mf_12("div", _hoisted_42, [
                                  __mf_14(_component_VIcon, {
                                    icon: window.low ? 'mdi-alert-circle-outline' : 'mdi-battery-outline',
                                    size: "20",
                                    color: window.low ? 'error' : undefined
                                  }, null, 8, ["icon", "color"]),
                                  __mf_12("span", _hoisted_43, __mf_6(window.name), 1),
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
                                __mf_12("div", _hoisted_44, [
                                  (window.limit !== null && window.limit !== undefined)
                                    ? (__mf_17(), __mf_11("span", _hoisted_45, [
                                        __mf_13(__mf_6(__mf_3(formatAmount)(window.remaining_amount)) + " / " + __mf_6(__mf_3(formatAmount)(window.limit)), 1),
                                        (window.unit)
                                          ? (__mf_17(), __mf_11("span", _hoisted_46, __mf_6(window.unit), 1))
                                          : __mf_10("", true)
                                      ]))
                                    : (__mf_17(), __mf_11("span", _hoisted_47, "已用 " + __mf_6(__mf_3(formatAmount)(window.amount)), 1)),
                                  __mf_12("strong", _hoisted_48, __mf_6(__mf_3(formatPercent)(window.remaining)), 1)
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
                                ], 8, _hoisted_49),
                                (window.resets_at || window.runs_out_at)
                                  ? (__mf_17(), __mf_11("div", _hoisted_50, [
                                      (window.resets_at)
                                        ? (__mf_17(), __mf_11("span", _hoisted_51, "重置 " + __mf_6(__mf_3(formatTime)(window.resets_at)), 1))
                                        : __mf_10("", true),
                                      (window.runs_out_at)
                                        ? (__mf_17(), __mf_11("span", _hoisted_52, "预计用尽 " + __mf_6(__mf_3(formatTime)(window.runs_out_at)), 1))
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
                ], 512), [
                  [__mf_1, isGroupExpanded(group.key)]
                ])
              ], 2))
            }), 128))
          ])
        ]),
        _: 1
      })
    ])
  ]))
}
}

};
const Page = /*#__PURE__*/_export_sfc(_sfc_main, [['__scopeId',"data-v-26bf945c"]]);

export { Page as default };
