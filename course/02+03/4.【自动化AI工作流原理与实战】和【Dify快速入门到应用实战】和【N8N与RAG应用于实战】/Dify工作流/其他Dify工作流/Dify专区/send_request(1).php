<!DOCTYPE html>
<html lang="zh-CN">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, minimum-scale=1.0">
    <title>EOGEE智能会话助手</title>
    <link href="https://unpkg.com/layui@2.9.8/dist/css/layui.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.7.0/styles/github.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.7.0/highlight.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/dompurify/3.0.5/purify.min.js"></script>
    <link rel="stylesheet" href="./style.css">
</head>

<body>
    <nav class="header-nav">
        <div class="nav-container">
            <div class="nav-logo">EOGEE</div>
            <div class="nav-menu">
                <a href="#">功能</a>
                <a href="#">知识库</a>
                <a href="#">文档</a>
                <a href="#">登录</a>
            </div>
        </div>
    </nav>

    <div class="container">
        <div class="layui-card-header">
            <h1 class="layui-font-18 layui-font-bold">智能会话助手</h1>
        </div>

        <div class="chat-container" id="chatContainer">
            <!-- 对话历史将动态添加到这里 -->
        </div>

        <div class="input-container">
            <div class="input-group">
                <input type="text" class="layui-input query-input" placeholder="请输入您的问题..." id="queryInput">
                <div class="ctrl-btns">
                    <button class="layui-btn layui-btn-primary" onclick="stopStream()" type="button">
                        停止
                    </button>
                    <button class="layui-btn" onclick="startStream()" type="button">
                        发送
                    </button>
                </div>
            </div>
        </div>
    </div>

    <script src="https://unpkg.com/layui@2.9.8/dist/layui.js"></script>
    <script>
        marked.setOptions({
            breaks: true,
            highlight: code => {
                const result = hljs.highlightAuto(code)
                return result.value
            }
        })

        let controller = null;
        let currentResponse = null;
        let markdownContent = '';
        let renderScheduled = false;
        const chatContainer = document.getElementById('chatContainer');
        const queryInput = document.getElementById('queryInput');

        async function startStream() {
            const question = queryInput.value.trim();
            if (!question) return;

            addUserMessage(question);
            queryInput.value = '';

            const url = 'http://localhost/v1/chat-messages';
            const payload = {
                "inputs": {},
                "query": question,
                "response_mode": "streaming",
                "conversation_id": "",
                "user": "abc-123"
            };

            try {
                controller = new AbortController();
                markdownContent = '';
                currentResponse = addBotMessageContainer();

                const response = await fetch(url, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': 'Bearer REDACTED'
                    },
                    body: JSON.stringify(payload),
                    signal: controller.signal
                });

                if (!response.ok) throw new Error(`HTTP错误: ${response.status}`);

                const reader = response.body.getReader();
                const decoder = new TextDecoder('utf-8');
                let buffer = '';

                while (true) {
                    const { done, value } = await reader.read();
                    if (done) break;

                    buffer += decoder.decode(value, { stream: true });
                    
                    // 处理完整的数据块
                    let boundary;
                    while ((boundary = buffer.indexOf('\n')) !== -1) {
                        const chunk = buffer.slice(0, boundary);
                        buffer = buffer.slice(boundary + 1);
                        
                        if (chunk.startsWith('data: ')) {
                            try {
                                const data = JSON.parse(chunk.slice(6));
                                if (data.answer) {
                                    markdownContent += data.answer;
                                    scheduleRender();
                                }
                            } catch (e) {
                                console.warn('解析错误:', e);
                            }
                        }
                    }
                }

            } catch (error) {
                if (error.name !== 'AbortError') {
                    layui.layer.msg(`错误: ${error.message}`, { icon: 2 });
                }
            } finally {
                finalizeStream();
            }
        }

        function scheduleRender() {
            if (!renderScheduled) {
                renderScheduled = true;
                requestAnimationFrame(() => {
                    renderContent();
                    renderScheduled = false;
                });
            }
        }

        function renderContent() {
            const dirty = marked.parse(markdownContent);
            const clean = DOMPurify.sanitize(dirty);
            
            if (currentResponse.container.innerHTML !== clean) {
                currentResponse.container.innerHTML = clean;
                
                // 强制布局更新
                void currentResponse.container.offsetHeight;
                
                // 精确滚动控制
                currentResponse.anchor.scrollIntoView({
                    behavior: 'auto',
                    block: 'nearest',
                    inline: 'start'
                });
                
                // 高亮代码块
                hljs.highlightAll();
            }
        }

        function finalizeStream() {
            controller = null;
            currentResponse = null;
            markdownContent = '';
        }

        function addUserMessage(content) {
            const div = document.createElement('div');
            div.className = 'message-item';
            div.innerHTML = `
                <div class="message-user">用户</div>
                <div class="message-bubble user-message"><div class="message-content">${DOMPurify.sanitize(content)}</div></div>`;
            chatContainer.appendChild(div);
        }

        function addBotMessageContainer() {
            const div = document.createElement('div');
            div.className = 'message-item';
            div.innerHTML = `
                <div class="message-user">助手</div>
                <div class="message-bubble bot-message"><div class="message-content"></div></div><div class="anchor"></div>`;            
            chatContainer.appendChild(div);
            return {
                container: div.querySelector('.message-content'),
                anchor: div.querySelector('.anchor')
            };
        }

        function stopStream() {
            if (controller) {
                controller.abort();
                controller = null;
                layui.layer.msg('请求已中止', { icon: 0 });
            }
        }

        queryInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                startStream();
            }
        });
    </script>
</body>
</html>