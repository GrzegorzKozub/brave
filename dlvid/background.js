const HOST = 'com.greg.dlvid';

const notify = (id, options) =>
  chrome.notifications.create(id, {
    type: 'basic',
    iconUrl: 'icon-128.png',
    title: 'Download video',
    message: '',
    ...options,
  });

chrome.action.onClicked.addListener(({ url }) => {
  if (!/^https?:/i.test(url ?? '')) return;

  const id = crypto.randomUUID();
  let title = url;
  let finished = false;

  const finish = (finalId, options) => {
    finished = true;
    chrome.notifications.clear(id);
    notify(finalId, { title, ...options });
  };

  const port = chrome.runtime.connectNative(HOST);

  port.onMessage.addListener((message) => {
    if (message.title) {
      title = message.title;
      notify(id, { title, message: 'Downloading' });
    } else if ('done' in message) {
      finish(message.done ?? id, {
        message: message.done ? 'Downloaded, click to play' : 'Downloaded',
      });
    } else if ('error' in message) {
      finish(id, { message: message.error });
    }
  });

  port.onDisconnect.addListener(() => {
    const error = chrome.runtime.lastError?.message;
    if (!finished) finish(id, { message: error ?? 'Download failed' });
  });

  port.postMessage({ url });
});

chrome.notifications.onClicked.addListener((id) => {
  chrome.notifications.clear(id);
  if (!/[/\\]/.test(id)) return;
  chrome.runtime.sendNativeMessage(
    HOST,
    { play: id },
    () => void chrome.runtime.lastError,
  );
});
