chrome.action.onClicked.addListener(({ url }) => {
  if (!/^https?:/i.test(url ?? '')) return;
  chrome.runtime.sendNativeMessage(
    'com.greg.ytdlp',
    { url },
    () => void chrome.runtime.lastError,
  );
});
