chrome.runtime.onMessage.addListener((data, sender, reply) => {
  fetch("http://127.0.0.1:5057", {method: "POST", body: JSON.stringify(data)})
    .then(r => r.json()).then(reply).catch(() => reply({}));
  return true;  // the answer comes later
});
