// cast.js — one signature colour per recurring character, identical in every shot.
export const CAST = {
  you:        { top: 'tshirt', color: '#3a6ea5', head: 'curly' },                         // YOU — blue tee, curly hair
  mike:       { top: 'tshirt', color: '#3fb950', head: 'none' },                          // Mike from accounting — green tee
  boss:       { top: 'suit', color: '#24222c', color2: '#d64a33', face: 'glasses', head: 'none' }, // boss — dark suit, red tie
  coworker:   { top: 'tracksuit', color: '#8a5ad6', color2: '#e8dcff', head: 'bun' },      // Dana — purple
  grandma:    { top: 'dress', color: '#f29ac0', face: 'glasses', head: 'bun' },           // the cookie lady — pink dress
  neighbor:   { top: 'tshirt', color: '#6b5a4a', head: 'cap', headColor: '#f2c21a' },     // lawn neighbor — yellow cap
  influencer: { top: 'dress', color: '#e84393', head: 'ponytail' },                       // influencer — magenta
  politician: { top: 'suit', color: '#1f2d4f', color2: '#3a7ae0', head: 'none' },          // candidate — navy suit, blue tie
  yeller:     { top: 'hoodie', color: '#d64a33', head: 'none' },                           // the man who yells — red-orange hoodie
  waiter:     { top: 'labcoat', head: 'none' },                                            // waiter — white
  jordan:     { top: 'hoodie', color: '#e07a5f', head: 'ponytail' },                       // the ex — coral hoodie
  sam:        { top: 'hoodie', color: '#1f8a8a', head: 'hood', headColor: '#1f8a8a' },   // best friend — teal hoodie, hood up
};
export const outfit = (id) => CAST[id] || { top: 'none' };
