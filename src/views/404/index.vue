<template>
  <div class="container">
    <h1>404</h1>
    <h2>Oops! Page not found.</h2>
    <p>The page you are looking for might have been removed, had its name changed, or is temporarily unavailable.</p>
    <button @click="goHome">返回首页</button>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

const goHome = () => {
  router.push('/home');
};
</script>

<style scoped>
.container {
  text-align: center;
  margin-top: 50px;
}
h1 {
  font-size: 100px;
  color: #333;
}
h2 {
  font-size: 24px;
  color: #666;
}
p {
  font-size: 18px;
  color: #999;
  margin-bottom: 30px;
}
button {
  padding: 10px 20px;
  background-color: #007BFF;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-size: 16px;
}
button:hover {
  background-color: #0056b3;
}
</style>