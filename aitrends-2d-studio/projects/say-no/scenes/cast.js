// cast.js — one signature colour per character, identical in every shot.
export const CAST = {
  you:      { top: 'tshirt', color: '#3a6ea5', head: 'curly' },                                  // YOU — blue tee
  riley:    { top: 'dress', color: '#f2b31a', head: 'ponytail' },                                // Riley — yellow dress
  kim:      { top: 'tracksuit', color: '#5aa6a0', color2: '#d8f0ec', head: 'bun' },             // Mrs. Kim, hallway neighbor — teal
  patel:    { top: 'tshirt', color: '#c27c3a', face: 'glasses', head: 'none' },                  // Mr. Patel, stove neighbor — ochre
  kid:      { top: 'tshirt', color: '#6bc46b', head: 'spiky', kid: true },                       // dinosaur kid
  lady:     { top: 'dress', color: '#d86aa8', head: 'bun' },                                     // song-stuck lady — pink
  busman:   { top: 'tshirt', color: '#7a7a8a', head: 'cap', headColor: '#3a7ae0' },             // late man — grey, blue cap
  barista:  { top: 'labcoat', head: 'ponytail' },                                                // barista — white apron
  boss:     { top: 'suit', color: '#24222c', color2: '#d64a33', face: 'glasses', head: 'none' }, // boss — dark suit, red tie
  mike:     { top: 'tshirt', color: '#3fb950', head: 'none' },                                   // Mike — green tee
  dana:     { top: 'tracksuit', color: '#8a5ad6', color2: '#e8dcff', head: 'bun' },             // Dana — purple
  ben:      { top: 'hoodie', color: '#8b5e3c', face: 'glasses', head: 'none' },                  // Ben from IT — brown hoodie
  linda:    { top: 'dress', color: '#b48ad6', face: 'glasses', head: 'bun' },                    // Linda, the lottery grandmother — lavender
  mom:      { top: 'dress', color: '#d86aa8', head: 'bun' },                                     // Mom (phone only)
  frank:    { top: 'suit', color: '#2f6b4f', color2: '#f2c21a', head: 'none' },                  // Riley's dad — dark green
  tasha:    { top: 'hoodie', color: '#e84393', head: 'ponytail' },                               // Tasha — magenta hoodie
  stranger: { top: 'trench', color: '#2a2a33', head: 'fedora', headColor: '#2a2a33' },          // the stranger — dark trench, fedora
};
Object.assign(CAST, {
  jo:       { top: 'labcoat', head: 'ponytail' },                                                // Jo, the millionaire barista — white apron
  suitman:  { top: 'suit', color: '#5a6170', color2: '#f2c21a', face: 'sunglasses', head: 'none' }, // suit man, deep in debt — grey suit
  grandma:  { top: 'dress', color: '#9a7bc0', face: 'glasses', head: 'bun' },                    // coupon grandma — lilac
  host:     { top: 'suit', color: '#24222c', color2: '#ffffff', head: 'none' },                  // restaurant host
  walt:     { top: 'trench', color: '#7a6a52', head: 'beanie', headColor: '#a0442c' },          // Walt, park bench — brown coat, red beanie
});
export const outfit = (id) => CAST[id] || { top: 'none' };
Object.assign(CAST, {
  dave:      { top: 'hoodie', color: '#e8892c', head: 'cap', headColor: '#2f6b4f' },              // Dave, the neighbour — orange hoodie, green cap
  icecream:  { top: 'labcoat', head: 'cap', headColor: '#e84393' },                                // ice cream man — white coat, pink cap
  kid2:      { top: 'tshirt', color: '#e8c21a', head: 'curly', kid: true },
  kid3:      { top: 'tshirt', color: '#d86aa8', head: 'ponytail', kid: true },
  robber:    { top: 'hoodie', color: '#3b3f48', head: 'beanie', headColor: '#121214' },           // bank robber
  waitress:  { top: 'dress', color: '#e84393', head: 'ponytail' },
  bouncer:   { top: 'tshirt', color: '#24222c', face: 'sunglasses', head: 'none' },
  teen:      { top: 'hoodie', color: '#5a6170', head: 'spiky' },
  tvman:     { top: 'suit', color: '#3a7ae0', color2: '#f2c21a', head: 'none' },                  // Channel 9 man — bright blue suit
  president: { top: 'suit', color: '#1f2a44', color2: '#d64a33', head: 'none' },
  cop:       { top: 'suit', color: '#22346a', color2: '#22346a', head: 'cap', headColor: '#22346a' },
  convict:   { top: 'tracksuit', color: '#f07a1a', color2: '#ffd2a8', head: 'none' },             // escaped prisoner — orange jumpsuit
  romeo:     { top: 'tshirt', color: '#c94f4f', head: 'none' },                                    // man on his knees — red shirt
  jenny:     { top: 'dress', color: '#7fb3e6', head: 'ponytail' },                                // Jenny — light blue dress
  marcus:    { top: 'suit', color: '#5b4636', color2: '#e0c9a6', head: 'none' },                  // Marcus, Riley's ex — brown suit
  teller:    { top: 'dress', color: '#5aa6a0', head: 'bun' },
});
