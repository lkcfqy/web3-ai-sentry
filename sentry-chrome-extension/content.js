// content.js
console.log("Web3 AI Sentry [content.js]: Script loaded.");

// 匹配以太坊地址
const addressRegex = /\b(0x[a-fA-F0-9]{40})\b/g;

// 存储已查询过的地址，避免重复API请求
const checkedAddresses = new Set();

function scanAndMarkAddresses() {
  
  // 查找所有包含 '0x' 文本的链接和 span 元素
  const elements = document.querySelectorAll('a, span');

  elements.forEach(el => {
    // 检查元素的文本或链接
    let textToScan = el.href || el.textContent;
    if (!textToScan) return;

    const match = textToScan.match(addressRegex);
    if (match) {
      const address = match[0];

      // 如果已经检查过，跳过
      if (checkedAddresses.has(address)) {
        return;
      }
      
      // 标记为已检查
      checkedAddresses.add(address);
      
      //console.log(`[Sentry] Found potential address: ${address}. Sending to background...`);

      // 向 background.js 发送消息以检查此地址
      chrome.runtime.sendMessage(
        { type: "CHECK_ADDRESS", address: address },
        (response) => {
          
          // 确保 response 存在
          if (chrome.runtime.lastError) {
            console.error(`[Sentry] Message failed: ${chrome.runtime.lastError.message}`);
            return;
          }
          
          if (!response) {
            console.error(`[Sentry] Received empty response for ${address}. (Is background.js 'return true;' missing?)`);
            return;
          }
          
          // 检查API返回的风险
          if (response.risk === "high") {
            console.warn(`[Sentry] HIGH RISK DETECTED: ${address}`);
            
            // 创建一个警告标签
            const tag = document.createElement('span');
            tag.className = 'sentry-high-risk-tag';
            tag.textContent = `🚨 AI 高风险 (${response.probability})`;
            
            // 将标签插入到地址元素之后
            el.insertAdjacentElement('afterend', tag);
          }
        }
      );
    }
  });
}

// 首次运行
scanAndMarkAddresses();

// Etherscan 是动态网站，内容会变化，所以我们设置一个观察者
// (比 setInterval 效率更高)
const observer = new MutationObserver((mutations) => {
  // 简单起见，只要DOM有变动就重新扫描，可以加防抖优化
  scanAndMarkAddresses();
});

// 观察 body 子树的变化
observer.observe(document.body, {
  childList: true,
  subtree: true
});