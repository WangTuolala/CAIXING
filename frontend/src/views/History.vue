<template>
  <div class="history-page">
    <div class="container">
      <h1>📜 搜索历史</h1>
      
      <div class="history-list" v-if="histories.length > 0">
        <el-card 
          v-for="item in histories" 
          :key="item.id" 
          class="history-item"
          @click="repeatSearch(item)"
        >
          <div class="history-type">
            <span class="type-badge">{{ getTypeLabel(item.query_type) }}</span>
          </div>
          <div class="history-content">
            <p v-if="item.query_type === 'text2image'">{{ item.query_content }}</p>
            <p v-else>🖼️ 图片搜索</p>
          </div>
          <div class="history-meta">
            <span>{{ item.result_count }} 个结果</span>
            <span>{{ formatDate(item.created_at) }}</span>
          </div>
        </el-card>
      </div>
      
      <el-empty v-else description="暂无搜索历史" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../utils/api'

const router = useRouter()
const histories = ref([])

const getTypeLabel = (type) => {
  const labels = {
    'text2image': '📝 以文搜图',
    'image2text': '📄 以图搜文',
    'image2image': '🖼️ 以图搜图'
  }
  return labels[type] || type
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadHistory = async () => {
  try {
    const res = await api.get('/search/history')
    histories.value = res.data
  } catch (error) {
    ElMessage.error('加载历史失败')
  }
}

const repeatSearch = (item) => {
  if (item.query_type === 'text2image') {
    router.push({ path: '/search', query: { mode: 'text2image', q: item.query_content } })
  } else {
    router.push('/search')
  }
}

onMounted(loadHistory)
</script>

<style scoped>
.history-page {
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

.history-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.history-item {
  cursor: pointer;
  transition: transform 0.3s;
}

.history-item:hover {
  transform: translateX(10px);
}

.history-type {
  margin-bottom: 10px;
}

.type-badge {
  background: #667eea;
  color: white;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
}

.history-content p {
  font-size: 1rem;
  color: #333;
  margin: 10px 0;
}

.history-meta {
  display: flex;
  justify-content: space-between;
  color: #999;
  font-size: 0.85rem;
}
</style>
