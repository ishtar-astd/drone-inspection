import { createRouter, createWebHashHistory } from "vue-router";
import {constantRoute}  from './routes';

//创建路由
const router = createRouter({
  //路由模式hash
  history: createWebHashHistory(),
  // history: createWebHashHistory(import.meta.env.BASE_URL),
  routes: constantRoute,
  //滚动行为
  scrollBehavior() {
    return {
      left: 0,
      top: 0
    }
  }
})

import { clearInspection } from '../views/planeRoute/inspectionSession'
router.afterEach((to, _from, failure) => {
  if (!failure && !['EditLine','Line'].includes(String(to.name))) clearInspection()
})
export default router;
