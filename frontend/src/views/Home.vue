<template>
  <div class="home">
    <div class="hero">
      <h1>🔍 跨模态图文智能检索系统</h1>
      <p>基于 Chinese-CLIP 实现中文文本与图像的智能语义检索</p>
      
      <div class="hero-actions">
        <el-button type="primary" size="large" @click="$router.push('/login')">
          立即体验
        </el-button>
        <el-button size="large" @click="$router.push('/register')">
          注册账号
        </el-button>
      </div>
      
      <div class="features">
        <div class="feature-card">
          <div class="feature-icon">📝</div>
          <h3>以文搜图</h3>
          <p>输入文字描述，智能匹配相关图像</p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">🖼️</div>
          <h3>以图搜文</h3>
          <p>上传图片，检索关联文本描述</p>
        </div>
        <div class="feature-card">
          <div class="feature-icon">🔎</div>
          <h3>以图搜图</h3>
          <p>上传图片，查找相似图像</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
</script>

<style scoped>
.home {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero {
  text-align: center;
  color: white;
  padding: 40px;
}

.hero h1 {
  font-size: 3rem;
  margin-bottom: 20px;
}

.hero p {
  font-size: 1.2rem;
  opacity: 0.9;
  margin-bottom: 40px;
}

.hero-actions {
  margin-bottom: 60px;
}

.hero-actions .el-button {
  margin: 0 10px;
  padding: 20px 40px;
  font-size: 1.1rem;
}

.features {
  display: flex;
  justify-content: center;
  gap: 30px;
  flex-wrap: wrap;
}

.feature-card {
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 30px;
  width: 250px;
  transition: transform 0.3s;
}

.feature-card:hover {
  transform: translateY(-10px);
}

.feature-icon {
  font-size: 3rem;
  margin-bottom: 15px;
}

.feature-card h3 {
  margin-bottom: 10px;
  font-size: 1.3rem;
}

.feature-card p {
  opacity: 0.8;
  font-size: 0.95rem;
}
</style>
