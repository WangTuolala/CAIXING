<template>
  <div class="search-page">
    <div class="search-container">
      <!-- 搜索模式选择 -->
      <div class="search-tabs">
        <el-radio-group v-model="searchMode" @change="clearResults">
          <el-radio-button value="text2image">📝 以文搜图</el-radio-button>
          <el-radio-button value="image2text">📄 以图搜文</el-radio-button>
          <el-radio-button value="image2image">🖼️ 以图搜图</el-radio-button>
        </el-radio-group>
      </div>

      <!-- 搜索输入区 -->
      <div class="search-input-area">
        <!-- 文本输入模式 -->
        <div v-if="searchMode === 'text2image'" class="text-input">
          <el-input
            v-model="queryText"
            type="textarea"
            :rows="3"
            placeholder="请输入中文描述，如：一只可爱的猫咪在草地上玩耍"
            size="large"
            @keyup.enter="handleSearch"
          />
        </div>

        <!-- 图像输入模式 -->
        <div v-else class="image-input">
          <el-upload
            ref="uploadRef"
            class="image-uploader"
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleImageChange"
            accept="image/*"
          >
            <div class="upload-area" :class="{ 'has-image': previewImage }">
              <img v-if="previewImage" :src="previewImage" class="preview-image" />
              <div v-else class="upload-placeholder">
                <el-icon :size="50"><Picture /></el-icon>
                <p>点击或拖拽上传图片</p>
              </div>
            </div>
          </el-upload>
          <el-button v-if="previewImage" text type="danger" @click="clearImage">
            清除图片
          </el-button>
        </div>

        <!-- 搜索按钮 -->
        <div class="search-button">
          <el-button 
            type="primary" 
            size="large" 
            :loading="loading"
            :disabled="!canSearch"
            @click="handleSearch"
          >
            🔍 搜索
          </el-button>
        </div>
      </div>

      <!-- 搜索结果 -->
      <div v-if="results.length > 0" class="results-area">
        <div class="results-header">
          <span>找到 {{ results.length }} 个结果</span>
        </div>
        
        <div class="results-grid">
          <div 
            v-for="(item, index) in results" 
            :key="index" 
            class="result-card"
            @click="handleFavorite(item)"
          >
            <!-- 图像结果 -->
            <img 
              v-if="item.filepath" 
              :src="'/api/v1/static/' + item.filepath" 
              class="result-image"
              @error="handleImageError"
            />
            <!-- 文本结果 -->
            <div v-if="item.content" class="result-text">
              <p>{{ item.content }}</p>
            </div>
            <!-- 相似度 -->
            <div class="result-score">
              相似度: {{ (item.score * 100).toFixed(1) }}%
            </div>
            <!-- 收藏按钮 -->
            <div class="result-favorite">
              <el-icon><Star /></el-icon>
            </div>
          </div>
        </div>
      </div>

      <!-- 空结果提示 -->
      <div v-else-if="searched && !loading" class="empty-results">
        <el-empty description="未找到匹配的结果" />
      </div>

      <!-- 提示信息 -->
      <div v-if="!searched && !loading" class="search-tips">
        <p>💡 提示：选择搜索模式后，输入文本描述或上传图片开始搜索</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Picture, Star } from '@element-plus/icons-vue'
import api from '../utils/api'

const searchMode = ref('text2image')
const queryText = ref('')
const previewImage = ref('')
const imageFile = ref(null)
const loading = ref(false)
const searched = ref(false)
const results = ref([])
const uploadRef = ref(null)

const canSearch = computed(() => {
  if (searchMode.value === 'text2image') {
    return queryText.value.trim().length > 0
  } else {
    return !!previewImage.value
  }
})

const clearResults = () => {
  results.value = []
  searched.value = false
}

const clearImage = () => {
  previewImage.value = ''
  imageFile.value = null
  clearResults()
}

const handleImageChange = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target.result
    imageFile.value = file.raw
    clearResults()
  }
  reader.readAsDataURL(file.raw)
}

const handleImageError = (e) => {
  e.target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMjAwIiBoZWlnaHQ9IjIwMCIgZmlsbD0iI2YzZjRmNiIvPjx0ZXh0IHg9IjUwJSIgeT0iNTAlIiBkb21pbmFudC1iYXNlbGluZT0ibWlkZGxlIiB0ZXh0LWluY29ub3Blcj0ibm8tY2hhbmdlIiBmb250LXNpemU9IjE0IiBmaWxsPSIjOTk5Ij5JbnZhbGlkIEltYWdlPC90ZXh0Pjwvc3ZnPg=='
}

const handleSearch = async () => {
  if (!canSearch.value) return
  
  loading.value = true
  searched.value = true
  results.value = []
  
  try {
    let res
    
    if (searchMode.value === 'text2image') {
      res = await api.post('/search/text2image', {
        query: queryText.value,
        top_k: 20
      })
    } else if (searchMode.value === 'image2text') {
      res = await api.post('/search/image2text', {
        image_base64: previewImage.value.split(',')[1],
        top_k: 20
      })
    } else {
      res = await api.post('/search/image2image', {
        image_base64: previewImage.value.split(',')[1],
        top_k: 20
      })
    }
    
    results.value = res.data.results
    
    if (results.value.length === 0) {
      ElMessage.info('未找到匹配的结果')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '搜索失败')
  } finally {
    loading.value = false
  }
}

const handleFavorite = async (item) => {
  try {
    const itemType = item.filepath ? 'image' : 'text'
    await api.post('/search/favorite', {
      item_type: itemType,
      item_id: item.id
    })
    ElMessage.success('收藏成功')
  } catch (error) {
    if (error.response?.status !== 400) {
      ElMessage.error('收藏失败')
    }
  }
}
</script>

<style scoped>
.search-page {
  min-height: 100vh;
  padding: 20px;
}

.search-container {
  max-width: 1200px;
  margin: 0 auto;
}

.search-tabs {
  text-align: center;
  margin-bottom: 30px;
}

.search-input-area {
  background: white;
  border-radius: 16px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  margin-bottom: 30px;
}

.text-input {
  margin-bottom: 20px;
}

.image-input {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.image-uploader {
  width: 100%;
  max-width: 400px;
}

.upload-area {
  border: 2px dashed #ddd;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.upload-area:hover,
.upload-area.has-image {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.preview-image {
  max-width: 100%;
  max-height: 300px;
  border-radius: 8px;
}

.upload-placeholder {
  color: #999;
}

.upload-placeholder p {
  margin-top: 10px;
}

.search-button {
  text-align: center;
  margin-top: 20px;
}

.search-button .el-button {
  padding: 15px 60px;
  font-size: 1.1rem;
}

.results-area {
  background: white;
  border-radius: 16px;
  padding: 30px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.results-header {
  margin-bottom: 20px;
  color: #666;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 20px;
}

.result-card {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: transform 0.3s;
}

.result-card:hover {
  transform: translateY(-5px);
}

.result-image {
  width: 100%;
  height: 180px;
  object-fit: cover;
}

.result-text {
  padding: 15px;
  height: 120px;
  overflow: hidden;
}

.result-text p {
  font-size: 0.9rem;
  color: #333;
}

.result-score {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.7));
  color: white;
  padding: 8px;
  text-align: center;
  font-size: 0.85rem;
}

.result-favorite {
  position: absolute;
  top: 10px;
  right: 10px;
  background: white;
  border-radius: 50%;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.result-card:hover .result-favorite {
  opacity: 1;
}

.empty-results {
  background: white;
  border-radius: 16px;
  padding: 60px;
}

.search-tips {
  text-align: center;
  color: white;
  opacity: 0.8;
}
</style>
