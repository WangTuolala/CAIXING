<template>
  <div class="favorites-page">
    <div class="container">
      <h1>⭐ 我的收藏</h1>
      
      <div class="favorites-list" v-if="favorites.length > 0">
        <el-card 
          v-for="item in favorites" 
          :key="item.id" 
          class="favorite-item"
        >
          <div class="favorite-info">
            <span class="type-badge">{{ item.item_type === 'image' ? '🖼️ 图片' : '📝 文本' }}</span>
            <span>ID: {{ item.item_id }}</span>
            <span>{{ formatDate(item.created_at) }}</span>
          </div>
          <el-button 
            type="danger" 
            text 
            @click="removeFavorite(item.id)"
          >
            取消收藏
          </el-button>
        </el-card>
      </div>
      
      <el-empty v-else description="暂无收藏内容" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../utils/api'

const favorites = ref([])

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

const loadFavorites = async () => {
  try {
    const res = await api.get('/search/favorites')
    favorites.value = res.data
  } catch (error) {
    ElMessage.error('加载收藏失败')
  }
}

const removeFavorite = async (id) => {
  try {
    await ElMessageBox.confirm('确定要取消收藏吗？', '提示', {
      type: 'warning'
    })
    await api.delete(`/search/favorite/${id}`)
    ElMessage.success('取消收藏成功')
    loadFavorites()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消收藏失败')
    }
  }
}

onMounted(loadFavorites)
</script>

<style scoped>
.favorites-page {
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

.favorites-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.favorite-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.favorite-info {
  display: flex;
  gap: 15px;
  align-items: center;
}

.type-badge {
  background: #667eea;
  color: white;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
}
</style>
