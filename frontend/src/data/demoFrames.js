function createDemoImage(robotX, robotY, accent) {
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540">
      <defs>
        <linearGradient id="wall" x2="0" y2="1">
          <stop stop-color="#172538"/>
          <stop offset="1" stop-color="#101a2a"/>
        </linearGradient>
        <linearGradient id="floor" x2="0" y2="1">
          <stop stop-color="#26374a"/>
          <stop offset="1" stop-color="#101925"/>
        </linearGradient>
      </defs>
      <rect width="960" height="540" fill="#0b1220"/>
      <path d="M0 40 480 0l480 40v275H0z" fill="url(#wall)"/>
      <path d="m0 315 480-65 480 65v225H0z" fill="url(#floor)"/>
      <path d="m0 315 480-65 480 65M0 390l480-73 480 73M0 470l480-80 480 80M120 540l140-272m100 272 65-285m170 285-30-285m185 285-125-272" fill="none" stroke="#61758a" stroke-opacity=".24" stroke-width="2"/>
      <g stroke="#7590a8" stroke-opacity=".55" stroke-width="5" fill="#1b2a3b">
        <path d="M68 120h175v190H68zM62 120h188v14H62zM62 203h188v12H62zM62 292h188v14H62z"/>
        <path d="M717 102h175v208H717zM711 102h188v14H711zM711 193h188v12H711zM711 292h188v14H711z"/>
      </g>
      <g fill="#42566b" opacity=".85">
        <rect x="84" y="150" width="60" height="42" rx="4"/>
        <rect x="155" y="150" width="74" height="42" rx="4"/>
        <rect x="83" y="230" width="87" height="42" rx="4"/>
        <rect x="181" y="230" width="48" height="42" rx="4"/>
        <rect x="735" y="134" width="77" height="46" rx="4"/>
        <rect x="823" y="134" width="57" height="46" rx="4"/>
        <rect x="735" y="224" width="55" height="47" rx="4"/>
        <rect x="801" y="224" width="79" height="47" rx="4"/>
      </g>
      <path d="M480 30v218" stroke="#52667a" stroke-opacity=".3" stroke-width="3"/>
      <g transform="translate(${robotX} ${robotY})">
        <ellipse cy="27" rx="53" ry="17" fill="#030810" opacity=".45"/>
        <rect x="-42" y="-18" width="84" height="42" rx="12" fill="${accent}" stroke="#a5f3fc" stroke-opacity=".75" stroke-width="3"/>
        <rect x="-18" y="-37" width="36" height="24" rx="8" fill="#c4f1f5"/>
        <circle cx="-25" cy="27" r="9" fill="#07111d" stroke="#91a9bc" stroke-width="4"/>
        <circle cx="25" cy="27" r="9" fill="#07111d" stroke="#91a9bc" stroke-width="4"/>
        <circle cx="0" cy="-25" r="4" fill="#102235"/>
      </g>
      <text x="480" y="505" text-anchor="middle" fill="#8ca1b5" font-family="sans-serif" font-size="16" letter-spacing="4">DEMO SCENE · NOT GENERATED</text>
    </svg>
  `
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`
}

export const demoFrames = [
  {
    id: 'demo-frame-01',
    label: 'Demo frame 01',
    source: 'demo',
    src: createDemoImage(423, 404, '#168ba4'),
  },
  {
    id: 'demo-frame-02',
    label: 'Demo frame 02',
    source: 'demo',
    src: createDemoImage(481, 369, '#147f9a'),
  },
  {
    id: 'demo-frame-03',
    label: 'Demo frame 03',
    source: 'demo',
    src: createDemoImage(543, 414, '#226f96'),
  },
]
