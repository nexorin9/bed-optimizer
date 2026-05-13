// 床位热力图渲染器
// 状态：0=空床(绿), 1=占用(橙), 2=锁定(红)

class BedGridRenderer {
    constructor() {
        this.currentWard = null;
        this.beds = [];
        this.patients = [];
        this.assignments = [];
    }

    // 初始化病区选择器
    initWardSelector(wards) {
        const container = document.getElementById('ward-buttons');
        if (!container) return;

        container.innerHTML = wards.map(ward => `
            <button class="ward-btn" data-ward="${ward.id}">${ward.name}</button>
        `).join('');

        container.querySelectorAll('.ward-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.ward-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                this.loadWardData(btn.dataset.ward);
            });
        });
    }

    // 加载病区床位数据
    async loadWardData(wardId) {
        try {
            const response = await fetch(`/api/beds/${wardId}`);
            if (!response.ok) throw new Error('Failed to fetch beds');
            const data = await response.json();
            this.beds = data.beds;
            this.currentWard = wardId;
            this.renderBedGrid();
        } catch (error) {
            console.error('Error loading ward data:', error);
            // 使用mock数据
            this.loadMockData();
        }
    }

    // 加载mock数据（无API时降级）
    loadMockData() {
        fetch('data/mock_bed_status.json')
            .then(r => r.json())
            .then(data => {
                this.beds = data.beds;
                this.renderBedGrid();
            });
    }

    // 渲染床位网格
    renderBedGrid() {
        const grid = document.getElementById('bed-grid');
        if (!grid) return;

        grid.innerHTML = this.beds.map(bed => {
            let statusClass = bed.status === 0 ? 'empty' : bed.status === 1 ? 'occupied' : 'locked';
            return `
                <div class="bed-cell ${statusClass}"
                     data-bed-id="${bed.bed_id}"
                     title="${bed.ward} - ${bed.bed_id}">
                    ${bed.bed_id.replace('B', '')}
                </div>
            `;
        }).join('');

        // 添加点击事件
        grid.querySelectorAll('.bed-cell').forEach(cell => {
            cell.addEventListener('click', () => this.showBedDetail(cell.dataset.bedId));
        });

        this.updateStats();
    }

    // 显示床位详情
    showBedDetail(bedId) {
        const bed = this.beds.find(b => b.bed_id === bedId);
        if (!bed) return;

        const overlay = document.getElementById('overlay');
        const detail = document.getElementById('bed-detail');
        const content = document.getElementById('bed-detail-content');

        const statusText = bed.status === 0 ? '空床' : bed.status === 1 ? '占用' : '锁定';
        const patient = bed.patient_id ? this.patients.find(p => p.patient_id === bed.patient_id) : null;

        content.innerHTML = `
            <div class="detail-row"><span>床位号:</span><span>${bed.bed_id}</span></div>
            <div class="detail-row"><span>病区:</span><span>${bed.ward}</span></div>
            <div class="detail-row"><span>科室:</span><span>${bed.dept}</span></div>
            <div class="detail-row"><span>状态:</span><span>${statusText}</span></div>
            ${bed.locked_reason ? `<div class="detail-row"><span>锁定原因:</span><span>${bed.locked_reason}</span></div>` : ''}
            ${patient ? `
                <div class="detail-row"><span>患者ID:</span><span>${patient.patient_id}</span></div>
                <div class="detail-row"><span>姓名:</span><span>${patient.name}</span></div>
                <div class="detail-row"><span>性别:</span><span>${patient.gender}</span></div>
                <div class="detail-row"><span>年龄:</span><span>${patient.age}</span></div>
                <div class="detail-row"><span>急诊级别:</span><span>${patient.emergency_level}</span></div>
            ` : '<div class="detail-row"><span>无患者</span><span></span></div>'}
        `;

        overlay.classList.add('show');
        detail.classList.add('show');
    }

    // 关闭详情弹窗
    closeBedDetail() {
        document.getElementById('overlay').classList.remove('show');
        document.getElementById('bed-detail').classList.remove('show');
    }

    // 更新统计信息
    updateStats() {
        const total = this.beds.length;
        const empty = this.beds.filter(b => b.status === 0).length;
        const occupied = this.beds.filter(b => b.status === 1).length;
        const locked = this.beds.filter(b => b.status === 2).length;

        document.getElementById('stat-total').textContent = total;
        document.getElementById('stat-empty').textContent = empty;
        document.getElementById('stat-occupied').textContent = occupied;
        document.getElementById('stat-locked').textContent = locked;
    }

    // 渲染推荐分配方案
    renderRecommendation(assignments) {
        const container = document.getElementById('recommendation-list');
        if (!container || !assignments) return;

        container.innerHTML = assignments.map(a => {
            const bed = this.beds.find(b => b.bed_id === a.bed_id);
            const patient = this.patients.find(p => p.patient_id === a.patient_id);
            return `
                <tr class="highlight-row">
                    <td>${patient?.name || a.patient_id}</td>
                    <td>${a.bed_id}</td>
                    <td>${patient?.dept || ''}</td>
                    <td>${patient?.emergency_level || ''}</td>
                </tr>
            `;
        }).join('');
    }

    // 高亮推荐的床位
    highlightRecommendedBeds(bedIds) {
        document.querySelectorAll('.bed-cell').forEach(cell => {
            cell.classList.remove('highlight');
            if (bedIds.includes(cell.dataset.bedId)) {
                cell.classList.add('highlight');
            }
        });
    }
}

// 全局实例
const bedGrid = new BedGridRenderer();

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    // 初始化病区选择器
    const wards = [
        { id: 'ward-1', name: '内科一病区' },
        { id: 'ward-2', name: '内科二病区' },
        { id: 'ward-3', name: '外科一病区' },
        { id: 'ward-4', name: '外科二病区' }
    ];
    bedGrid.initWardSelector(wards);

    // 默认加载第一个病区
    if (wards.length > 0) {
        bedGrid.loadWardData(wards[0].id);
        document.querySelector('.ward-btn')?.classList.add('active');
    }

    // 关闭弹窗事件
    document.getElementById('close-detail')?.addEventListener('click', () => {
        bedGrid.closeBedDetail();
    });

    document.getElementById('overlay')?.addEventListener('click', () => {
        bedGrid.closeBedDetail();
    });
});