chrome.runtime.onMessage.addListener(data => {
  fetch("http://127.0.0.1:5057", {method: "POST", body: JSON.stringify(data)}).catch(() => {});
});
