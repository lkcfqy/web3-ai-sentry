// popup.js (使用 background.js 作为通信中心)
document.addEventListener('DOMContentLoaded', function() {
  const checkButton = document.getElementById('checkButton');
  const addressInput = document.getElementById('addressInput');
  const resultDiv = document.getElementById('result');
  
  checkButton.addEventListener('click', function() {
    const address = addressInput.value.trim();
    if (!address) {
      resultDiv.textContent = "请输入地址。";
      return;
    }
    resultDiv.textContent = "查询中...";
    resultDiv.className = '';

    // 向 background.js 发送消息
    chrome.runtime.sendMessage(
      { type: "CHECK_ADDRESS", address: address },
      (response) => {
        if (chrome.runtime.lastError) {
          resultDiv.textContent = '查询失败: ' + chrome.runtime.lastError.message;
          resultDiv.className = 'high-risk';
          return;
        }

        if (response.error) {
          resultDiv.textContent = 'API错误: ' + response.message;
          resultDiv.className = 'high-risk';
        } else {
          resultDiv.textContent = response.message;
          resultDiv.className = response.risk === 'high' ? 'high-risk' : 'low-risk';
        }
      }
    );
  });
});