const { createApp } = Vue;

createApp({
    data() {
        return {
            selectedPlatform: 'hunter',
            searchQuery: 'web.body="hm.src"&&web.title="反差"',
            searchFilter: '',
            isRunning: false,
            isAnalyzing: false,
            showSettings: false,
            currentPage: 1,
            pageSize: 20,
            config: {
                platforms: {
                    hunter: { api_key: '', enabled: true },
                    fofa: { api_key: '', email: '', enabled: false },
                    zoomeye: { api_key: '', enabled: false }
                },
                settings: {
                    timeout: 10,
                    delay: 1,
                    page_size: 100,
                    max_pages: 1
                }
            },
            status: {
                running: false,
                progress: 0,
                total: 0,
                current_url: '',
                success_count: 0,
                fail_count: 0,
                results: [],
                message: ''
            },
            statusInterval: null,
            cacheInfo: {
                cache_entries: [],
                total_entries: 0
            }
        };
    },
    computed: {
        progressPercent() {
            if (this.status.total === 0) return 0;
            return Math.round((this.status.progress / this.status.total) * 100);
        },
        uniqueIds() {
            const ids = new Set();
            this.status.results.forEach(r => {
                if (r.baidu_stat_id !== 'N/A') {
                    ids.add(r.baidu_stat_id);
                }
            });
            return ids.size;
        },
        filteredResults() {
            if (!this.searchFilter) return this.status.results;
            const filter = this.searchFilter.toLowerCase();
            return this.status.results.filter(r =>
                r.url.toLowerCase().includes(filter) ||
                r.baidu_stat_id.toLowerCase().includes(filter)
            );
        },
        paginatedResults() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.filteredResults.slice(start, end);
        },
        totalPages() {
            return Math.ceil(this.filteredResults.length / this.pageSize);
        }
    },
    methods: {
        async loadConfig() {
            try {
                const response = await fetch('/api/config');
                this.config = await response.json();

                // 同时加载缓存信息
                await this.loadCacheInfo();
            } catch (error) {
                console.error('加载配置失败:', error);
            }
        },
        async loadCacheInfo() {
            try {
                const response = await fetch('/api/cache');
                this.cacheInfo = await response.json();
            } catch (error) {
                console.error('加载缓存信息失败:', error);
            }
        },
        async clearCache() {
            if (!confirm('确定要清空所有缓存吗？这将导致下次查询重新调用 API。')) {
                return;
            }

            try {
                const response = await fetch('/api/cache', { method: 'DELETE' });
                if (response.ok) {
                    await this.loadCacheInfo();
                    this.showNotification('缓存已清空', 'success');
                } else {
                    this.showNotification('清空缓存失败', 'error');
                }
            } catch (error) {
                console.error('清空缓存失败:', error);
                this.showNotification('清空缓存失败', 'error');
            }
        },
        formatDate(dateString) {
            if (!dateString) return '';
            const date = new Date(dateString);
            return date.toLocaleString('zh-CN');
        },
        async saveConfig() {
            try {
                await fetch('/api/config', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(this.config)
                });
                this.showSettings = false;
                this.showNotification('配置已保存', 'success');
            } catch (error) {
                console.error('保存配置失败:', error);
                this.showNotification('保存失败', 'error');
            }
        },
        async startTask() {
            if (!this.searchQuery.trim()) {
                this.showNotification('请输入搜索语法', 'error');
                return;
            }

            try {
                const response = await fetch('/api/start', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        platform: this.selectedPlatform,
                        query: this.searchQuery
                    })
                });

                if (response.ok) {
                    this.isRunning = true;
                    this.startStatusPolling();
                    this.showNotification('任务已启动', 'success');
                } else {
                    const error = await response.json();
                    this.showNotification(error.error || '启动失败', 'error');
                }
            } catch (error) {
                console.error('启动任务失败:', error);
                this.showNotification('启动失败', 'error');
            }
        },
        async stopTask() {
            try {
                await fetch('/api/stop', { method: 'POST' });
                this.isRunning = false;
                this.stopStatusPolling();
                this.showNotification('任务已停止', 'info');
            } catch (error) {
                console.error('停止任务失败:', error);
            }
        },
        async fetchStatus() {
            try {
                const response = await fetch('/api/status');
                const newStatus = await response.json();
                this.status = newStatus;

                if (newStatus.running) {
                    this.isRunning = true;
                } else {
                    this.isRunning = false;
                    this.stopStatusPolling();
                }
            } catch (error) {
                console.error('获取状态失败:', error);
            }
        },
        startStatusPolling() {
            this.stopStatusPolling();
            this.statusInterval = setInterval(() => {
                this.fetchStatus();
            }, 1000);
        },
        stopStatusPolling() {
            if (this.statusInterval) {
                clearInterval(this.statusInterval);
                this.statusInterval = null;
            }
        },
        async exportResults(format) {
            try {
                const response = await fetch('/api/export', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ format })
                });

                if (response.ok) {
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `results_${Date.now()}.${format}`;
                    document.body.appendChild(a);
                    a.click();
                    window.URL.revokeObjectURL(url);
                    document.body.removeChild(a);
                    this.showNotification('导出成功', 'success');
                } else {
                    this.showNotification('导出失败', 'error');
                }
            } catch (error) {
                console.error('导出失败:', error);
                this.showNotification('导出失败', 'error');
            }
        },
        async analyzeResults() {
            if (this.status.results.length === 0) {
                this.showNotification('没有可分析的结果', 'error');
                return;
            }

            // 获取成功提取的 URL
            const successUrls = this.status.results
                .filter(r => r.status === 'success')
                .map(r => r.url)
                .slice(0, 10); // 限制最多分析10个

            if (successUrls.length === 0) {
                this.showNotification('没有成功提取的网站可供分析', 'error');
                return;
            }

            this.isAnalyzing = true;
            this.showNotification(`开始分析 ${successUrls.length} 个网站的源代码...`, 'info');

            try {
                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ urls: successUrls })
                });

                if (response.ok) {
                    const data = await response.json();
                    this.showAnalysisResults(data.results);
                    this.showNotification(`分析完成！成功分析 ${data.success_count}/${data.total} 个网站`, 'success');
                } else {
                    const error = await response.json();
                    this.showNotification(error.error || '分析失败', 'error');
                }
            } catch (error) {
                console.error('分析失败:', error);
                this.showNotification('分析失败', 'error');
            } finally {
                this.isAnalyzing = false;
            }
        },
        showAnalysisResults(results) {
            // 创建分析结果弹窗
            const modal = document.createElement('div');
            modal.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
            modal.innerHTML = `
                <div class="bg-white rounded-xl p-6 max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
                    <div class="flex justify-between items-center mb-6">
                        <h2 class="text-2xl font-bold">源代码分析结果</h2>
                        <button onclick="this.parentElement.parentElement.parentElement.remove()" class="text-gray-400 hover:text-gray-600">
                            <i class="fas fa-times text-xl"></i>
                        </button>
                    </div>
                    <div class="space-y-4">
                        ${results.map(result => this.renderAnalysisResult(result)).join('')}
                    </div>
                </div>
            `;
            document.body.appendChild(modal);
        },
        renderAnalysisResult(result) {
            if (!result.success) {
                return `
                    <div class="border border-red-200 rounded-lg p-4">
                        <h3 class="font-semibold text-red-600">${result.url}</h3>
                        <p class="text-red-500">分析失败: ${result.error}</p>
                    </div>
                `;
            }

            const technologies = Object.entries(result.technologies)
                .filter(([tech, info]) => info.confidence > 30)
                .map(([tech, info]) => `<span class="px-2 py-1 bg-blue-100 text-blue-800 rounded text-xs">${tech} (${info.confidence}%)</span>`)
                .join(' ');

            const jsAnalysis = result.javascript_analysis;
            const structAnalysis = result.structure_analysis;

            return `
                <div class="border border-gray-200 rounded-lg p-4">
                    <h3 class="font-semibold text-lg mb-2">${structAnalysis.meta_info.title || result.url}</h3>
                    <p class="text-sm text-gray-600 mb-3">${result.url}</p>

                    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-3">
                        <div class="text-center p-2 bg-blue-50 rounded">
                            <div class="text-lg font-bold text-blue-600">${jsAnalysis.external_scripts.length}</div>
                            <div class="text-xs text-gray-600">JS 文件</div>
                        </div>
                        <div class="text-center p-2 bg-green-50 rounded">
                            <div class="text-lg font-bold text-green-600">${structAnalysis.links.internal.length}</div>
                            <div class="text-xs text-gray-600">内部链接</div>
                        </div>
                        <div class="text-center p-2 bg-purple-50 rounded">
                            <div class="text-lg font-bold text-purple-600">${structAnalysis.forms.length}</div>
                            <div class="text-xs text-gray-600">表单</div>
                        </div>
                    </div>

                    ${technologies ? `
                        <div class="mb-3">
                            <h4 class="text-sm font-medium text-gray-700 mb-2">检测到的技术栈:</h4>
                            <div class="space-x-1">${technologies}</div>
                        </div>
                    ` : ''}

                    ${jsAnalysis.third_party_services.length > 0 ? `
                        <div class="mb-3">
                            <h4 class="text-sm font-medium text-gray-700 mb-2">第三方服务:</h4>
                            <div class="space-x-1">
                                ${jsAnalysis.third_party_services.map(service =>
                                    `<span class="px-2 py-1 bg-yellow-100 text-yellow-800 rounded text-xs">${service}</span>`
                                ).join(' ')}
                            </div>
                        </div>
                    ` : ''}

                    ${jsAnalysis.security_issues.length > 0 ? `
                        <div class="mb-3">
                            <h4 class="text-sm font-medium text-red-700 mb-2">安全问题:</h4>
                            <div class="space-y-1">
                                ${jsAnalysis.security_issues.map(issue =>
                                    `<div class="text-sm text-red-600">⚠️ ${issue}</div>`
                                ).join('')}
                            </div>
                        </div>
                    ` : ''}
                </div>
            `;
        },
        applyTemplate(type) {
            if (type === 'baidu') {
                this.searchQuery = 'web.body="hm.src"&&web.title="反差"';
            } else if (type === 'domain') {
                this.searchQuery = 'domain="example.com"&&web.body="hm.src"';
            }
        },
        getStatusClass(status) {
            const classes = {
                'success': 'bg-green-100 text-green-800',
                'no_stat_found': 'bg-yellow-100 text-yellow-800',
                'fetch_failed': 'bg-red-100 text-red-800'
            };
            return classes[status] || 'bg-gray-100 text-gray-800';
        },
        getStatusText(status) {
            const texts = {
                'success': '成功',
                'no_stat_found': '未找到',
                'fetch_failed': '失败'
            };
            return texts[status] || status;
        },
        showNotification(message, type = 'info') {
            // 简单的通知实现
            const colors = {
                'success': 'bg-green-500',
                'error': 'bg-red-500',
                'info': 'bg-blue-500'
            };

            const notification = document.createElement('div');
            notification.className = `fixed top-4 right-4 ${colors[type]} text-white px-6 py-3 rounded-lg shadow-lg z-50 transition-opacity`;
            notification.textContent = message;
            document.body.appendChild(notification);

            setTimeout(() => {
                notification.style.opacity = '0';
                setTimeout(() => document.body.removeChild(notification), 300);
            }, 3000);
        }
    },
    mounted() {
        this.loadConfig();
        this.fetchStatus();
    },
    beforeUnmount() {
        this.stopStatusPolling();
    }
}).mount('#app');
