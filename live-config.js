// Firebase settings for live rooms (see live.js). null = live rooms switched off; the boards work as before.
// These values are public: they ship in the page for every visitor. database.rules.json is what protects the data.
window.LIVE_CONFIG = {
  apiKey: "AIzaSyDsi933OXui-XDkwCEfqpvAhkeyYKCwwlk",
  authDomain: "wnba-expansion-sim.firebaseapp.com",
  databaseURL: "https://wnba-expansion-sim-default-rtdb.firebaseio.com",
  projectId: "wnba-expansion-sim",
  storageBucket: "wnba-expansion-sim.firebasestorage.app",
  messagingSenderId: "449133474431",
  appId: "1:449133474431:web:19015080f64c22d761c54a"
};
// Trial: rooms show only on pages opened with ?live=1. Set this to true to show them to everyone.
window.LIVE_PUBLIC = false;
