import { defineStore } from 'pinia';

const storageKey = 'buildingInspection.areas.v1';

export const useDangerAreaStore = defineStore('dangerArea', {
  state: () => ({
    // 存储建筑巡检区列表
    dangerAreas: [],
    // 标记是否显示建筑巡检区
    isDangerAreasVisible: true
  }),
  actions: {
    // 添加建筑巡检区
    addDangerArea(area) {
      this.dangerAreas.push(area);
      this.saveToLocalStorage();
    },
    // 删除指定 ID 的建筑巡检区
    deleteDangerArea(areaId) {
      this.dangerAreas = this.dangerAreas.filter(area => area.id !== areaId);
      this.saveToLocalStorage();
    },
    // 更新建筑巡检区信息
    updateDangerArea(updatedArea) {
    // 使用 findIndex 方法遍历 this.dangerAreas 数组，查找 id 与 updatedArea.id 相等的元素。
    // 若找到匹配元素，返回其索引；若未找到，返回 -1。
      const index = this.dangerAreas.findIndex(area => area.id === updatedArea.id);
      if (index !== -1) {
        //...this.dangerAreas[index] 将原对象的所有属性展开为键值对。...updatedArea 将更新对象的属性展开为键值对。
        //合并创建新对象：JavaScript 会将这两组键值对合并为一个新对象。如果有重复的键，后面的（即 updatedArea 中的）会覆盖前面的。
        //替换原数组元素：将合并后的新对象赋值回数组的 index 位置。
        this.dangerAreas[index] = { ...this.dangerAreas[index], ...updatedArea }; // 合并更新
        this.saveToLocalStorage();
      }
    },
    // 从本地存储加载建筑巡检区
    loadFromLocalStorage() {
      try {
        const parsed = JSON.parse(localStorage.getItem(storageKey) ?? '[]');
        this.dangerAreas = Array.isArray(parsed) ? parsed : [];
      } catch {
        this.dangerAreas = [];
      }
    },
    // 保存建筑巡检区到本地存储
    saveToLocalStorage() {
      localStorage.setItem(storageKey, JSON.stringify(this.dangerAreas));
    },
    // 显示所有建筑巡检区
    showAllDangerAreas() {
      this.isDangerAreasVisible = true;
    },
    // 隐藏所有建筑巡检区
    hideAllDangerAreas() {
      this.isDangerAreasVisible = false;
    },

  }
});
