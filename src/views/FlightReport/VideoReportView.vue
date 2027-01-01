<script setup lang="ts">
import ThemeDrawing from '@/components/ThemeDrawing.vue'
import {computed,onMounted,ref,shallowRef} from 'vue'
import {useRouter} from 'vue-router'
import {ElMessage} from 'element-plus'
import {Back,Document,Download,Edit,Plus,Printer,VideoCamera} from '@element-plus/icons-vue'
import {readReport,saveReport,reportData,getReplay,definition,time,reviewStates,sourceHeaders,reviewHeaders,
  type Review,type Report} from './videoReport'

const router = useRouter()
const report = ref<Report | undefined>(readReport())
const data = computed(()=>report.value ? reportData(report.value) : undefined)
const replay = getReplay()
const editing = ref(false)
const exporting = ref(false)
const selectedImage = ref('')
const editingTrack = shallowRef<Review>()
const status = ref('')
const note = ref('')
const extra = ref({inspector:'',date:'',location:'',comment:''})
const page = ref<HTMLElement>()
onMounted(()=>{
  const main=page.value?.closest('.layout_main')
  if (main) main.scrollTop=0
})
function toVideo(resume=false, at=0) {
  const query = resume && replay ? {resume: replay.detection.id, at:String(at)} : {}
  router.push({name:'VideoInspection',query})
}
function persist(){
  if (report.value && !saveReport(report.value)) ElMessage.warning('浏览器空间不足，请在刷新前导出当前报告')
}
function editInfo() {
  if (!report.value) return
  const {inspector,date,location,comment}=report.value
  extra.value={inspector,date,location,comment}
  editing.value=true
}
function updateInfo(){
  if (!report.value) return
  Object.assign(report.value,extra.value)
  editing.value=false
  persist()
}
function editReview(track:Review) {
  editingTrack.value=track
  status.value=track.status
  note.value=track.note
}
function updateReview(){
  if (!editingTrack.value) return
  Object.assign(editingTrack.value,{status:status.value,note:note.value})
  editingTrack.value=undefined
  persist()
}
async function download() {
  if (!report.value) return
  exporting.value=true
  try {
    const {downloadReport} = await import('./reportWord')
    await downloadReport(report.value)
  } catch { ElMessage.error('报告导出失败，可选择打印并另存为 PDF') }
  finally { exporting.value=false }
}
function printReport(){
  const old=document.title
  document.title='无人机巡检报告-'+report.value!.sources[0].detected.slice(0,10)
  window.print()
  document.title=old
}
</script>
<template>
  <article ref="page" class="command-view mission-page video-report">
    <header class="command-page-heading">
      <ThemeDrawing/>
      <div>
        <h1>无人机巡检报告</h1>
        <p v-if="report">建筑目标检测　最近检测时间 {{ report.sources[report.sources.length-1].detected }}</p>
      </div>
      <div class="command-actions screen-only">
        <el-button :icon="Document" @click="router.push({name:'Data_analysis',query:{inspection:'building'}})">建筑巡检台账</el-button>
        <el-button :icon="Back" @click="toVideo(true)">返回视频检测</el-button>
        <template v-if="report">
          <el-button :icon="Plus" @click="router.push({name:'VideoInspection',query:{append:'1'}})">追加视频</el-button>
          <el-button :icon="Printer" @click="printReport">打印 / 存为 PDF</el-button>
          <el-button type="primary" :icon="Download" :loading="exporting" @click="download">导出 Word 报告</el-button>
        </template>
      </div>
    </header>
    <template v-if="report && data">
      <section class="command-panel basic">
        <div class="identity">
          <span>巡检日期 <b>{{ report.date || '未登记' }}</b></span>
          <span>巡检人员 <b>{{ report.inspector || '未登记' }}</b></span>
          <span>巡检地点 <b>{{ report.location || '未登记' }}</b></span>
          <button class="text-btn screen-only" @click="editInfo"><el-icon><Edit/></el-icon>编辑信息与备注</button>
        </div>
        <div class="metrics">
          <div><span>分析视频</span><strong>{{ report.sources.length }} <small>段</small></strong></div>
          <div><span>累计视频时长</span><strong>{{ time(data.duration) }}</strong></div>
          <div><span>单帧最多检出</span><strong>{{ data.peak }} <small>个</small></strong></div>
          <div><span>检出帧占比</span><strong>{{ data.coverage }}</strong></div>
          <div><span>待核查轨迹</span><strong>{{ data.pending }} <small>/ {{ data.tracks.length }} 条</small></strong></div>
        </div>
      </section>
      <section class="command-panel insight">
        <h2>分析结论</h2>
        <p>{{ data.conclusion }}</p>
        <p class="muted">{{ definition }}</p>
        <p v-if="report.comment" class="comment">巡检备注　{{ report.comment }}</p>
      </section>
      <section class="command-panel gallery">
        <div class="command-panel-heading">
          <h2>巡检关键帧</h2><span class="muted">{{ data.method }}</span>
        </div>
        <div v-if="data.evidence.length" class="samples">
          <figure v-for="(shot,i) in data.evidence" :key="i">
            <button class="image-btn" aria-label="放大关键帧" @click="selectedImage=shot.image">
              <img :src="shot.image" :alt="shot.caption"/>
            </button>
            <figcaption>{{ shot.caption }}
              <button v-if="replay?.detection.id===shot.source.id" class="text-btn screen-only" @click="toVideo(true,shot.frame/shot.source.fps)">回看</button>
            </figcaption>
          </figure>
        </div>
        <p v-else class="missing">当前视频无法提取关键帧，检测统计已保留。</p>
      </section>
      <section class="command-panel tables">
        <div class="command-panel-heading"><h2>巡检结果</h2></div>
        <div class="table-wrap">
          <table><thead><tr><th>巡检项目</th><th>状态</th><th>分析说明</th></tr></thead>
            <tbody><tr v-for="row in data.results" :key="row[0]">
              <td v-for="(cell,j) in row" :key="j">{{ cell }}</td>
            </tr></tbody>
          </table>
        </div>
      </section>
      <section class="command-panel tables">
        <div class="command-panel-heading"><h2>视频汇总</h2></div>
        <div class="table-wrap">
          <table><thead><tr><th v-for="title in sourceHeaders" :key="title">{{ title }}</th></tr></thead>
            <tbody><tr v-for="(row,i) in data.sources" :key="i">
              <td v-for="(cell,j) in row" :key="j" :class="{filename:j===0}">{{ cell }}</td>
            </tr></tbody>
          </table>
        </div>
        <div v-if="data.settings.length" class="settings"><p v-for="item in data.settings" :key="item">{{ item }}</p></div>
      </section>
      <section v-if="data.tracks.length" class="command-panel tables reviews">
        <div class="command-panel-heading"><h2>轨迹核查明细</h2><span class="muted">共 {{ data.tracks.length }} 条轨迹</span></div>
        <div class="table-wrap">
          <table><thead><tr><th v-for="title in reviewHeaders" :key="title">{{ title }}</th><th class="screen-only">操作</th></tr></thead>
            <tbody>
              <tr v-for="(row,i) in data.rows" :key="row[0]">
                <td v-for="(cell,j) in row" :key="j" :class="{remark:j===5}">
                  <span v-if="j===4" class="command-status" :data-status="cell">{{ cell }}</span>
                  <template v-else>{{ cell }}</template>
                </td>
                <td class="screen-only">
                  <button class="text-btn" @click="editReview(data.tracks[i].track)">编辑</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
      <p class="muted screen-only">当前标签页保留最近一份报告。关闭页面前请导出，刷新后将无法回看原视频。</p>
    </template>
    <section v-else class="command-panel empty">
      <el-icon :size="42"><VideoCamera/></el-icon><h2>还没有视频巡检报告</h2>
      <p>请先完成视频检测，再点击“分析并生成报告”。</p>
      <el-button type="primary" @click="toVideo()">导入视频</el-button>
    </section>
    <el-dialog v-model="editing" title="巡检信息与备注" width="min(480px,92vw)" class="report-modal">
      <form class="fields" @submit.prevent="updateInfo">
        <label>巡检日期<input v-model="extra.date" class="command-field" type="date"/></label>
        <label>巡检人员<input v-model.trim="extra.inspector" class="command-field" maxlength="50" placeholder="填写巡检人员姓名"/></label>
        <label>巡检地点<input v-model.trim="extra.location" class="command-field" maxlength="100" placeholder="填写实际巡检区域"/></label>
        <label>巡检备注<textarea v-model.trim="extra.comment" class="command-field" rows="3" maxlength="400"/></label>
        <div class="dialog-buttons"><el-button @click="editing=false">取消</el-button><el-button type="primary" native-type="submit">保存信息</el-button></div>
      </form>
    </el-dialog>
    <el-dialog :model-value="!!editingTrack" title="编辑核查记录" width="min(460px,92vw)" @close="editingTrack=undefined">
      <form class="fields" @submit.prevent="updateReview">
        <label>核查状态<select v-model="status" class="command-field"><option v-for="s in reviewStates" :key="s">{{ s }}</option></select></label>
        <label>核查备注<textarea v-model.trim="note" rows="3" class="command-field" maxlength="200"/></label>
        <div class="dialog-buttons"><el-button @click="editingTrack=undefined">取消</el-button><el-button type="primary" native-type="submit">保存核查</el-button></div>
      </form>
    </el-dialog>
    <el-dialog :model-value="!!selectedImage" title="巡检关键帧" width="min(1120px,95vw)" top="5vh" @close="selectedImage=''">
      <img v-if="selectedImage" class="zoom" :src="selectedImage" alt="巡检关键帧"/>
    </el-dialog>
  </article>
</template>
<style scoped src="./video-report.css"></style>
