// 工资管理系统 - 纯JavaScript实现
class SalaryManagementApp {
    constructor() {
        this.currentUser = null;
        this.isAdmin = false;
        this.token = localStorage.getItem('token');
        this.editingPosition = null;
        this.editingUser = null;
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.checkAuthStatus();
    }

    bindEvents() {
        // 登录表单
        document.getElementById('loginForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.login();
        });

        // 退出登录
        document.getElementById('logoutBtn').addEventListener('click', () => {
            this.logout();
        });

        // 导航菜单
        document.querySelectorAll('[data-tab]').forEach(tab => {
            tab.addEventListener('click', (e) => {
                e.preventDefault();
                this.setActiveTab(e.target.getAttribute('data-tab'));
            });
        });

        // 工作记录表单
        document.getElementById('workRecordForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.submitWorkRecord();
        });

        // 模态框关闭时重置表单
        document.getElementById('positionModal').addEventListener('hidden.bs.modal', () => {
            this.resetPositionForm();
        });

        document.getElementById('userModal').addEventListener('hidden.bs.modal', () => {
            this.resetUserForm();
        });
    }

    async checkAuthStatus() {
        if (this.token) {
            try {
                const response = await this.apiCall('/api/me', 'GET');
                if (response.success) {
                    this.currentUser = response.user;
                    this.isAdmin = this.currentUser.role === 'admin';
                    this.showDashboard();
                } else {
                    this.logout();
                }
            } catch (error) {
                console.error('获取用户信息失败:', error);
                this.logout();
            }
        } else {
            this.showLoginPage();
        }
    }

    showPage(pageId) {
        // 隐藏所有页面
        document.querySelectorAll('.container, .container-fluid').forEach(page => {
            if (page.id && page.id !== 'navbar') {
                page.classList.add('hidden');
            }
        });
        
        // 显示指定页面
        const targetPage = document.getElementById(pageId);
        if (targetPage) {
            targetPage.classList.remove('hidden');
        }
        
        // 显示/隐藏导航栏
        const navbar = document.getElementById('navbar');
        if (pageId === 'loginPage') {
            navbar.classList.add('hidden');
        } else {
            navbar.classList.remove('hidden');
            document.getElementById('userInfo').textContent = 
                `欢迎，${this.currentUser.username} (${this.isAdmin ? '管理员' : '员工'})`;
        }
    }

    showLoginPage() {
        this.showPage('loginPage');
        document.getElementById('loading').classList.add('hidden');
    }

    showDashboard() {
        document.getElementById('loading').classList.add('hidden');
        
        if (this.isAdmin) {
            this.showPage('adminDashboard');
            this.loadAdminData();
        } else {
            this.showPage('userDashboard');
            this.loadUserData();
            // 设置日期默认为今天
            document.getElementById('workDate').value = new Date().toISOString().split('T')[0];
        }
    }

    async login() {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        const isAdmin = document.getElementById('isAdmin').checked;
        
        const errorDiv = document.getElementById('loginError');
        errorDiv.classList.add('hidden');

        try {
            const response = await this.apiCall('/api/login', 'POST', {
                username,
                password,
                isAdmin
            });

            if (response.success) {
                this.token = response.token;
                localStorage.setItem('token', this.token);
                this.currentUser = response.user;
                this.isAdmin = response.user.role === 'admin';
                this.showDashboard();
            } else {
                errorDiv.textContent = response.message || '登录失败';
                errorDiv.classList.remove('hidden');
            }
        } catch (error) {
            errorDiv.textContent = '网络错误，请稍后重试';
            errorDiv.classList.remove('hidden');
        }
    }

    logout() {
        localStorage.removeItem('token');
        this.token = null;
        this.currentUser = null;
        this.isAdmin = false;
        this.showLoginPage();
    }

    setActiveTab(tabName) {
        // 更新导航菜单激活状态
        document.querySelectorAll('[data-tab]').forEach(tab => {
            if (tab.getAttribute('data-tab') === tabName) {
                tab.classList.add('active');
            } else {
                tab.classList.remove('active');
            }
        });

        // 显示对应的内容
        document.querySelectorAll('.tab-content').forEach(tab => {
            tab.classList.add('hidden');
        });
        
        const activeTab = document.getElementById(tabName + 'Tab');
        if (activeTab) {
            activeTab.classList.remove('hidden');
        }

        // 加载对应数据
        if (tabName === 'positions') {
            this.loadPositions();
        } else if (tabName === 'users') {
            this.loadUsers();
        } else if (tabName === 'workRecords') {
            // 设置默认日期为当月范围
            const today = new Date();
            const startDate = new Date(today.getFullYear(), today.getMonth(), 1);
            const endDate = new Date(today.getFullYear(), today.getMonth() + 1, 0);
            
            document.getElementById('filterStartDate').value = startDate.toISOString().split('T')[0];
            document.getElementById('filterEndDate').value = endDate.toISOString().split('T')[0];
            
            this.loadWorkRecords();
            this.loadUsersForFilter();
        }
    }

    // API调用封装
    async apiCall(url, method = 'GET', data = null) {
        const options = {
            method,
            headers: {
                'Authorization': 'Bearer ' + this.token
            }
        };

        if (data && (method === 'POST' || method === 'PUT')) {
            options.headers['Content-Type'] = 'application/json';
            options.body = JSON.stringify(data);
        }

        const response = await fetch(url, options);
        return response.json();
    }

    // 管理员数据加载
    async loadAdminData() {
        await this.loadPositions();
        await this.loadUsers();
        await this.loadWorkRecords();
    }

    async loadPositions() {
        try {
            const response = await this.apiCall('/api/positions');
            if (response.success) {
                this.renderPositions(response.positions);
            }
        } catch (error) {
            console.error('加载岗位失败:', error);
        }
    }

    async loadUsers() {
        try {
            const response = await this.apiCall('/api/admin/users?page=1&per_page=10');
            console.log('用户API响应:', response); // 调试日志
            if (response.success) {
                // API返回的数据结构是 {success: true, data: [...], pagination: {...}}
                this.renderUsers(response.data || []);
            }
        } catch (error) {
            console.error('加载用户失败:', error);
        }
    }

    async loadWorkRecords() {
        try {
            // 构建筛选参数
            let url = '/api/work-records?page=1';
            
            const startDate = document.getElementById('filterStartDate').value;
            const endDate = document.getElementById('filterEndDate').value;
            const userId = document.getElementById('filterUser').value;
            
            if (startDate) url += `&start_date=${startDate}`;
            if (endDate) url += `&end_date=${endDate}`;
            if (userId) url += `&user_id=${userId}`;
            
            const response = await this.apiCall(url);
            if (response.success) {
                this.renderWorkRecords(response.data || []);
                // 显示分页信息
                this.renderPagination(response.pagination);
            }
        } catch (error) {
            console.error('加载工作记录失败:', error);
        }
    }

    // 筛选工作记录
    async filterWorkRecords() {
        await this.loadWorkRecords();
    }

    // 重置筛选
    resetWorkRecordsFilter() {
        // 设置默认日期为当月范围
        const today = new Date();
        const startDate = new Date(today.getFullYear(), today.getMonth(), 1);
        const endDate = new Date(today.getFullYear(), today.getMonth() + 1, 0);
        
        document.getElementById('filterStartDate').value = startDate.toISOString().split('T')[0];
        document.getElementById('filterEndDate').value = endDate.toISOString().split('T')[0];
        document.getElementById('filterUser').value = '';
        this.loadWorkRecords();
    }

    // 加载员工列表到筛选下拉框
    async loadUsersForFilter() {
        try {
            const response = await this.apiCall('/api/admin/users?page=1&per_page=100');
            console.log('筛选用户API响应:', response); // 调试日志
            if (response.success) {
                const userSelect = document.getElementById('filterUser');
                userSelect.innerHTML = '<option value="">所有员工</option>';
                
                (response.data || []).forEach(user => {
                    const option = document.createElement('option');
                    option.value = user.id;
                    option.textContent = user.username;
                    userSelect.appendChild(option);
                });
            }
        } catch (error) {
            console.error('加载员工列表失败:', error);
        }
    }

    // 员工数据加载
    async loadUserData() {
        await this.loadMyWorkRecords();
    }

    async loadMyWorkRecords() {
        try {
            const response = await this.apiCall('/api/work-records?page=1&per_page=10');
            if (response.success) {
                // 修复：API返回的是data字段，不是records字段
                this.renderMyWorkRecords(response.data || []);
            }
        } catch (error) {
            console.error('加载工作记录失败:', error);
        }
    }

    // 渲染分页信息
    renderPagination(pagination) {
        const paginationDiv = document.getElementById('workRecordsPagination');
        if (!paginationDiv) return;
        
        paginationDiv.innerHTML = '';
        
        const { page, pages, per_page, total } = pagination || {};
        if (!pages || pages <= 1) return;
        
        // 创建分页控件
        const paginationHtml = `
            <div class="d-flex justify-content-between align-items-center">
                <small class="text-muted">第 ${page} 页，共 ${pages} 页，每页 ${per_page} 条，总计 ${total} 条记录</small>
                <nav>
                    <ul class="pagination pagination-sm mb-0">
                        ${page > 1 ? `<li class="page-item"><a class="page-link" href="#" onclick="app.loadWorkRecordsPage(${page - 1})">上一页</a></li>` : ''}
                        ${Array.from({length: Math.min(5, pages)}, (_, i) => {
                            const pageNum = Math.max(1, page - 2) + i;
                            if (pageNum > pages) return '';
                            return `<li class="page-item ${pageNum === page ? 'active' : ''}">
                                <a class="page-link" href="#" onclick="app.loadWorkRecordsPage(${pageNum})">${pageNum}</a>
                            </li>`;
                        }).join('')}
                        ${page < pages ? `<li class="page-item"><a class="page-link" href="#" onclick="app.loadWorkRecordsPage(${page + 1})">下一页</a></li>` : ''}
                    </ul>
                </nav>
            </div>
        `;
        
        paginationDiv.innerHTML = paginationHtml;
    }

    // 加载指定页面的工作记录
    async loadWorkRecordsPage(page) {
        try {
            let url = `/api/work-records?page=${page}`;
            
            const startDate = document.getElementById('filterStartDate').value;
            const endDate = document.getElementById('filterEndDate').value;
            const userId = document.getElementById('filterUser').value;
            
            if (startDate) url += `&start_date=${startDate}`;
            if (endDate) url += `&end_date=${endDate}`;
            if (userId) url += `&user_id=${userId}`;
            
            const response = await this.apiCall(url);
            if (response.success) {
                this.renderWorkRecords(response.data || []);
                this.renderPagination(response.pagination);
            }
        } catch (error) {
            console.error('加载工作记录失败:', error);
        }
    }

    // 渲染函数
    renderPositions(positions) {
        const tbody = document.getElementById('positionsTable');
        tbody.innerHTML = '';

        positions.forEach(position => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${position.name}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary me-2" onclick="app.editPosition(${position.id}, '${position.name}')">编辑</button>
                    <button class="btn btn-sm btn-outline-danger" onclick="app.deletePosition(${position.id})">删除</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }

    renderUsers(users) {
        const tbody = document.getElementById('usersTable');
        tbody.innerHTML = '';

        users.forEach(user => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${user.username}</td>
                <td>${user.position || user.position_name || '未分配'}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary me-2" onclick="app.editUser(${user.id}, '${user.username}', ${user.position_id || 'null'})">编辑</button>
                    <button class="btn btn-sm btn-outline-danger" onclick="app.deleteUser(${user.id})">删除</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    }

    renderWorkRecords(records) {
        const tbody = document.getElementById('workRecordsTable');
        tbody.innerHTML = '';

        if (!records || records.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">暂无工作记录</td></tr>';
            return;
        }

        records.forEach(record => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${record.username}</td>
                <td>${record.work_date}</td>
                <td>${record.model_type}</td>
                <td>${record.quantity}</td>
                <td>${new Date(record.created_at).toLocaleString()}</td>
            `;
            tbody.appendChild(tr);
        });
    }

    renderMyWorkRecords(records) {
        const tbody = document.getElementById('myWorkRecordsTable');
        tbody.innerHTML = '';

        if (!records || records.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted">暂无工作记录</td></tr>';
            return;
        }

        records.forEach(record => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${record.work_date}</td>
                <td>${record.model_type}</td>
                <td>${record.quantity}</td>
                <td>${new Date(record.created_at).toLocaleString()}</td>
            `;
            tbody.appendChild(tr);
        });
    }

    // 岗位管理
    showPositionForm() {
        this.editingPosition = null;
        document.getElementById('positionModalTitle').textContent = '新建岗位';
        document.getElementById('positionName').value = '';
        
        const modal = new bootstrap.Modal(document.getElementById('positionModal'));
        modal.show();
    }

    editPosition(id, name) {
        this.editingPosition = { id, name };
        document.getElementById('positionModalTitle').textContent = '编辑岗位';
        document.getElementById('positionName').value = name;
        
        const modal = new bootstrap.Modal(document.getElementById('positionModal'));
        modal.show();
    }

    async savePosition() {
        const name = document.getElementById('positionName').value.trim();
        
        if (!name) {
            alert('岗位名称不能为空');
            return;
        }

        try {
            let response;
            if (this.editingPosition) {
                response = await this.apiCall(`/api/admin/positions/${this.editingPosition.id}`, 'PUT', { name });
            } else {
                response = await this.apiCall('/api/admin/positions', 'POST', { name });
            }

            if (response.success) {
                const modal = bootstrap.Modal.getInstance(document.getElementById('positionModal'));
                modal.hide();
                await this.loadPositions();
            } else {
                alert(response.message || '操作失败');
            }
        } catch (error) {
            alert('网络错误，请重试');
        }
    }

    async deletePosition(id) {
        if (!confirm('确定要删除这个岗位吗？')) return;

        try {
            const response = await this.apiCall(`/api/admin/positions/${id}`, 'DELETE');
            if (response.success) {
                await this.loadPositions();
            } else {
                alert(response.message || '删除失败');
            }
        } catch (error) {
            alert('网络错误，请重试');
        }
    }

    resetPositionForm() {
        this.editingPosition = null;
        document.getElementById('positionName').value = '';
    }

    // 用户管理
    async showUserForm() {
        this.editingUser = null;
        document.getElementById('userModalTitle').textContent = '新建员工';
        document.getElementById('userUsername').value = '';
        document.getElementById('userPassword').value = '';
        
        // 加载岗位选项
        await this.loadPositionOptions();
        
        const modal = new bootstrap.Modal(document.getElementById('userModal'));
        modal.show();
    }

    async editUser(id, username, positionId) {
        this.editingUser = { id, username, position_id: positionId };
        document.getElementById('userModalTitle').textContent = '编辑员工';
        document.getElementById('userUsername').value = username;
        document.getElementById('userPassword').value = '';
        
        // 加载岗位选项
        await this.loadPositionOptions(positionId);
        
        const modal = new bootstrap.Modal(document.getElementById('userModal'));
        modal.show();
    }

    async loadPositionOptions(selectedId = null) {
        const select = document.getElementById('userPosition');
        select.innerHTML = '<option value="">请选择岗位</option>';
        
        try {
            const response = await this.apiCall('/api/positions');
            if (response.success) {
                response.positions.forEach(position => {
                    const option = document.createElement('option');
                    option.value = position.id;
                    option.textContent = position.name;
                    if (selectedId && position.id === selectedId) {
                        option.selected = true;
                    }
                    select.appendChild(option);
                });
            }
        } catch (error) {
            console.error('加载岗位选项失败:', error);
        }
    }

    async saveUser() {
        const username = document.getElementById('userUsername').value.trim();
        const password = document.getElementById('userPassword').value;
        const positionId = document.getElementById('userPosition').value || null;
        
        if (!username) {
            alert('用户名不能为空');
            return;
        }

        if (!this.editingUser && !password) {
            alert('密码不能为空');
            return;
        }

        const data = { username };
        if (password) data.password = password;
        if (positionId) data.position_id = parseInt(positionId);

        try {
            let response;
            if (this.editingUser) {
                response = await this.apiCall(`/api/users/${this.editingUser.id}`, 'PUT', data);
            } else {
                response = await this.apiCall('/api/admin/users', 'POST', data);
            }

            if (response.success) {
                const modal = bootstrap.Modal.getInstance(document.getElementById('userModal'));
                modal.hide();
                await this.loadUsers();
            } else {
                alert(response.message || '操作失败');
            }
        } catch (error) {
            alert('网络错误，请重试');
        }
    }

    async deleteUser(id) {
        if (!confirm('确定要删除这个员工吗？')) return;

        try {
            const response = await this.apiCall(`/api/admin/users/${id}`, 'DELETE');
            if (response.success) {
                await this.loadUsers();
            } else {
                alert(response.message || '删除失败');
            }
        } catch (error) {
            alert('网络错误，请重试');
        }
    }

    resetUserForm() {
        this.editingUser = null;
        document.getElementById('userUsername').value = '';
        document.getElementById('userPassword').value = '';
        document.getElementById('userPosition').value = '';
    }

    // 工作记录提交
    async submitWorkRecord() {
        const workDate = document.getElementById('workDate').value;
        const modelType = document.getElementById('modelType').value.trim();
        const quantityInput = document.getElementById('quantity').value;
        
        const errorDiv = document.getElementById('workRecordError');
        errorDiv.classList.add('hidden');

        if (!workDate || !modelType || !quantityInput) {
            errorDiv.textContent = '请填写完整的工作记录信息';
            errorDiv.classList.remove('hidden');
            return;
        }

        // 验证数量格式
        const quantity = parseInt(quantityInput);
        if (isNaN(quantity) || quantity < 1) {
            errorDiv.textContent = '数量必须是大于0的整数';
            errorDiv.classList.remove('hidden');
            return;
        }

        try {
            const response = await this.apiCall('/api/work-records', 'POST', {
                work_date: workDate,
                model_type: modelType,
                quantity: quantity
            });

            if (response.success) {
                // 重置表单
                document.getElementById('workRecordForm').reset();
                document.getElementById('workDate').value = new Date().toISOString().split('T')[0];
                document.getElementById('modelType').value = '';
                document.getElementById('quantity').value = '';
                
                // 重新加载记录
                await this.loadMyWorkRecords();
                
                errorDiv.textContent = '工作记录提交成功';
                errorDiv.classList.remove('hidden');
                errorDiv.classList.remove('alert-danger');
                errorDiv.classList.add('alert-success');
                
                // 3秒后隐藏成功消息
                setTimeout(() => {
                    errorDiv.classList.add('hidden');
                }, 3000);
            } else {
                errorDiv.textContent = response.message || '提交失败，请重试';
                errorDiv.classList.remove('hidden');
                errorDiv.classList.remove('alert-success');
                errorDiv.classList.add('alert-danger');
            }
        } catch (error) {
            errorDiv.textContent = '网络错误，请检查连接后重试';
            errorDiv.classList.remove('hidden');
            errorDiv.classList.remove('alert-success');
            errorDiv.classList.add('alert-danger');
        }
    }
}

// 初始化应用
let app;
document.addEventListener('DOMContentLoaded', function() {
    app = new SalaryManagementApp();
});

// 导出工作记录
async function exportWorkRecords() {
    const monthInput = document.getElementById('exportMonth');
    const month = monthInput.value;
    
    if (!month) {
        alert('请选择要导出的月份');
        return;
    }
    
    try {
        // 获取当前token
        const token = localStorage.getItem('token');
        if (!token) {
            alert('请先登录');
            return;
        }
        
        // 构建导出URL
        const url = `/api/work-records/export?month=${month}`;
        
        // 使用fetch下载文件
        const response = await fetch(url, {
            method: 'GET',
            headers: {
                'Authorization': 'Bearer ' + token
            }
        });
        
        if (response.ok) {
            // 创建下载链接
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = downloadUrl;
            
            // 从响应头获取文件名，如果没有则使用默认名称
            const contentDisposition = response.headers.get('Content-Disposition');
            let filename = `${month}月工资表.xlsx`;
            if (contentDisposition) {
                const filenameMatch = contentDisposition.match(/filename="(.+)"/);
                if (filenameMatch) {
                    filename = filenameMatch[1];
                }
            }
            
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(downloadUrl);
            
            alert('导出成功！文件已开始下载');
        } else {
            const errorData = await response.json();
            alert(errorData.message || '导出失败');
        }
    } catch (error) {
        console.error('导出错误:', error);
        alert('导出失败，请检查网络连接');
    }
}

// 全局函数供HTML调用
function showPositionForm() { app.showPositionForm(); }
function showUserForm() { app.showUserForm(); }
function savePosition() { app.savePosition(); }
function saveUser() { app.saveUser(); }
function filterWorkRecords() { app.filterWorkRecords(); }
function resetWorkRecordsFilter() { app.resetWorkRecordsFilter(); }