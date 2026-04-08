<template>
  <div class="profile-page">
    <div class="container">
      <h1>👤 个人中心</h1>
      
      <el-card class="profile-card">
        <div class="profile-info">
          <div class="avatar">
            {{ user?.nickname?.charAt(0) || user?.username?.charAt(0) || 'U' }}
          </div>
          <div class="info">
            <h2>{{ user?.nickname || user?.username }}</h2>
            <p>@{{ user?.username }}</p>
            <p>注册时间: {{ formatDate(user?.created_at) }}</p>
          </div>
        </div>
      </el-card>
      
      <el-card class="stats-card">
        <h3>📊 数据统计</h3>
        <div class="stats-grid">
          <div class="stat-item">
            <span class="stat-value">{{ stats.imageCount }}</span>
            <span class="stat-label">上传图片</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ stats.textCount }}</span>
            <span class="stat-label">上传文本</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ stats.historyCount }}</span>
            <span class="stat-label">搜索次数</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ stats.favoriteCount }}</span>
            <span class="stat-label">收藏数量</span>
          </div>
        </div>
      </el-card>
      
      <el-card class="settings-card">
        <h3>⚙️ 账号设置</h3>
        <el-form :model="form" label-width="80px">
          <el-form-item label="昵称">
            <el-input v-model="form.nickname" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model="form.email" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="updateProfile">保存修改</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

const user = ref(null)
const stats = ref({
  imageCount: 0,
  textCount: 0,
  historyCount: 0,
  favoriteCount: 0
})

const form = reactive({
  nickname: '',
  email: ''
})

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const loadProfile = async () => {
  try {
    const res = await api.get('/auth/me')
    user.value = res.data
    form.nickname = res.data.nickname || ''
    form.email = res.data.email || ''
  } catch (error) {
    ElMessage.error('加载个人信息失败')
  }
}

const updateProfile = async () => {
  try {
    await api.put('/auth/me', {
      nickname: form.nickname,
      email: form.email
    })
    ElMessage.success('更新成功')
    loadProfile()
  } catch (error) {
    ElMessage.error('更新失败')
  }
}

// 加载统计数据
const loadStats = async () => {
  stats.value = {
    imageCount: 0,
    textCount: 0,
    historyCount: 0,
    favoriteCount: 0
  }
}

onMounted(() => {
  loadProfile()
  loadStats()
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  padding: 20px;
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

h1 {
  color: white;
  margin-bottom: 30px;
}

.profile-card {
  margin-bottom: 20px;
}

.profile-info {
  display: flex;
  align-items: center;
  gap: 30px;
}

.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  font-weight: bold;
}

.info h2 {
  margin-bottom: 5px;
}

.info p {
  color: #666;
  margin: 3px 0;
}

.stats-card {
  margin-bottom: 20px;
}

.stats-card h3 {
  margin-bottom: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
}

.stat-label {
  color: #666;
  font-size: 0.9rem;
}

.settings-card h3 {
  margin-bottom: 20px;
}
</style>
