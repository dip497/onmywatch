// A post office counter: two clerks (servers) and one parcel shelf. The ticket on the counter is the claim.
const mail = (x, y) => icon('mail', x, y, 1.3);
const clerk = (x, name) => person(x, 420, 1.5, ORANGE) + text(x, 235, name, 22);
const scene = () => `
  <path d="M0 600H1400V690H0z" fill="${INK}"/>
  <rect x="90" y="110" width="760" height="490" fill="#fff4ea" stroke="${INK}" stroke-width="7"/>
  <path d="M60 110H880L840 40H100z" fill="${RED}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/>
  ${text(470, 88, 'Report post office', 30, '#fff')}
  ${clerk(260, 'Server 1')}${clerk(660, 'Server 2')}
  <rect x="120" y="420" width="700" height="180" fill="#d98c5f" stroke="${INK}" stroke-width="7"/>
  <circle cx="460" cy="230" r="52" fill="#fff" stroke="${INK}" stroke-width="7"/>
  <path d="M460 230V192M460 230H434" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>${text(460, 312, '9:00', 22)}
  ${person(1160, 600, 2, BLUE)}${text(1160, 372, 'Mina', 24)}
  <g class="on-before">
    ${sign(260, 480, 180, 'I send it', RED)}${sign(660, 480, 180, 'I send it', RED)}
    <g class="p1">${mail(980, 440)}</g><g class="p2">${mail(980, 540)}</g>
    <g class="p3">${bubble(1010, 230, 300, ['Why do I get it twice?'], '#fff', 1160)}</g>
  </g>
  <g class="on-after">
    ${sign(260, 480, 220, 'I have the ticket', GREEN)}${sign(660, 480, 220, 'No ticket, I wait', '#fff', INK)}
    <g class="p1">${icon('page', 260, 552)}</g>
    <g class="p2">${mail(980, 490)}</g>
    <g class="p3">${bubble(1030, 230, 260, ['One report. Good.'], '#fff', 1160)}</g>
    ${pin(400, 480, 'c1')}${pin(660, 552, 'q1')}
  </g>`;
