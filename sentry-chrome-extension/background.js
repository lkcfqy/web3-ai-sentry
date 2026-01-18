// background.js

// 监听来自 content.js 或 popup.js 的消息
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  
  if (request.type === "CHECK_ADDRESS") {
    const address = request.address;
    
    // 调用您的 Python API
    fetch(`http://127.0.0.1:5000/check_address?address=${address}`)
      .then(response => {
        if (!response.ok) {
          // 如果网络或服务器出错
          throw new Error('API server returned an error');
        }
        return response.json();
      })
      .then(data => {
        // 成功，将 API 的结果 (data) 发送回给 content.js
        sendResponse(data);
      })
      .catch(error => {
        console.error("Sentry Background Error:", error.message);
        // 出错，发送一个包含错误信息的结果
        sendResponse({ 
          error: "Failed to connect to local API", 
          message: error.message 
        });
      });

    // ⬇️ 关键中的关键！⬇️
    // 保持消息通道打开，直到 fetch 异步操作完成
    return true; 
  }
});