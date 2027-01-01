import JSZip from 'jszip'
import { type Report, reportData, definition, sourceHeaders, reviewHeaders } from './videoReport'

// A self-contained Word document. Keep all user-provided text inside escaped w:t runs.
const xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
const rel = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
const word = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
const drawing = 'http://schemas.openxmlformats.org/drawingml/2006'
const pageWidth = 10320
function escapeText(text:string) {
  return text.replace(/[^\u0009\u000A\u000D\u0020-\uD7FF\uE000-\uFFFD\u{10000}-\u{10FFFF}]/gu,'')
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\r?\n/g,'</w:t><w:br/><w:t xml:space="preserve">')
}
const paragraph = (s:string,style='Normal') => '<w:p><w:pPr><w:pStyle w:val="'+style+'"/></w:pPr><w:r><w:t xml:space="preserve">'+escapeText(s)+'</w:t></w:r></w:p>'
const heading = (s:string) => paragraph(s,'Heading1')
function styles(){
  function style(id:string,size:number,before=0,after=70,bold=false,color='000000',center=false) {
    return '<w:style w:type="paragraph" w:styleId="'+id+'"><w:name w:val="'+id+'"/><w:pPr>'+
      (id==='Heading1'||id==='Title'?'<w:keepNext/>':'')+
      '<w:spacing w:before="'+before+'" w:after="'+after+'" w:line="'+(id.endsWith('Cell')?250:290)+'" w:lineRule="auto"/>'+
      (center?'<w:jc w:val="center"/>':'')+'</w:pPr><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>'+
      (bold?'<w:b/>':'')+'<w:color w:val="'+color+'"/><w:sz w:val="'+size+'"/></w:rPr></w:style>'
  }
  return xml+'<w:styles xmlns:w="'+word+'">'+style('Normal',21)+style('Title',38,0,130,true,'000000',true)+
    style('Heading1',25,165,80,true)+style('HeaderCell',18,0,0,true,'FFFFFF')+style('Cell',18,0,0)+
    style('Caption',17,30,30,false,'495968',true)+style('Note',18,55,50,false,'445463')+'</w:styles>'
}

function table(widths:number[],rows:string[][],images=false) {
  const col=widths.map(n=>Math.round(pageWidth*n/100))
  const borders=['top','left','bottom','right','insideH','insideV'].map(side=>
    '<w:'+side+' w:val="'+(images?'nil':'single')+'" w:sz="5" w:color="D9D9D9"/>').join('')
  return '<w:tbl><w:tblPr><w:tblW w:w="'+pageWidth+'" w:type="dxa"/><w:tblBorders>'+borders+
    '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar>'+
    ['top','left','bottom','right'].map(s=>'<w:'+s+' w:w="'+(s==='top'||s==='bottom'?54:74)+'" w:type="dxa"/>').join('')+
    '</w:tblCellMar></w:tblPr><w:tblGrid>'+col.map(w=>'<w:gridCol w:w="'+w+'"/>').join('')+'</w:tblGrid>'+
    rows.map((row,i)=>'<w:tr><w:trPr><w:cantSplit/>'+(!i&&!images?'<w:tblHeader/>':'')+'</w:trPr>'+
      row.map((value,j)=>'<w:tc><w:tcPr><w:tcW w:w="'+col[j]+'" w:type="dxa"/><w:shd w:fill="'+
        (images?'FFFFFF':!i?'25405A':i%2?'FFFFFF':'F2F6FA')+'"/><w:vAlign w:val="center"/></w:tcPr>'+
        (images?value:paragraph(value,i?'Cell':'HeaderCell'))+'</w:tc>').join('')+'</w:tr>').join('')+'</w:tbl>'
}

function picture(id:number,ratio:number){
  const w=Math.min(2020000,Math.round(1200000*ratio))
  const h=Math.round(w/ratio)
  const size=' cx="'+w+'" cy="'+h+'"'
  return '<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline><wp:extent'+size+
    '/><wp:docPr id="'+id+'" name="巡检关键帧 '+id+'"/><a:graphic><a:graphicData uri="'+drawing+'/picture"><pic:pic>'+
    '<pic:nvPicPr><pic:cNvPr id="'+id+'" name="frame'+id+'.jpg"/><pic:cNvPicPr/></pic:nvPicPr>'+
    '<pic:blipFill><a:blip r:embed="image'+id+'"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'+
    '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext'+size+'/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'+
    '</pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
}
function relations(content:string) {
  return xml+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+content+'</Relationships>'
}
export async function downloadReport(report: Report) {
  const zip=new JSZip()
  const d=reportData(report)
  const detected=report.sources[report.sources.length-1].detected
  zip.file('[Content_Types].xml',xml+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'+
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'+
    '<Default Extension="jpg" ContentType="image/jpeg"/>'+
    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'+
    '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>')
  zip.file('_rels/.rels',relations('<Relationship Id="main" Type="'+rel+'/officeDocument" Target="word/document.xml"/>'))
  zip.file('word/styles.xml',styles())
  let links='<Relationship Id="styles" Type="'+rel+'/styles" Target="styles.xml"/>'
  const images=d.evidence.map((shot,i)=>{
    const n=i+1
    zip.file('word/media/'+n+'.jpg',shot.image.split(',')[1],{base64:true})
    links+='<Relationship Id="image'+n+'" Type="'+rel+'/image" Target="media/'+n+'.jpg"/>'
    const [w,h]=shot.source.dimensions.split('×').map(Number)
    return picture(n,w/h||16/9)+paragraph(shot.caption,'Caption')
  })
  zip.file('word/_rels/document.xml.rels',relations(links))
  let body=paragraph('无人机巡检报告','Title')+
    paragraph('巡检日期　'+(report.date||'未登记')+'　　　巡检人员　'+(report.inspector||'未登记'))+
    paragraph('巡检地点　'+(report.location||'未登记'))+
    paragraph('最近检测时间　'+detected+'　　　'+d.method,'Note')+
    heading('分析结论')+paragraph(d.conclusion)+paragraph(definition,'Note')+
    (report.comment?paragraph('巡检备注　'+report.comment):'')
  if(images.length){
    body+=heading('巡检关键帧')
    const rows:string[][]=[]
    for(let i=0;i<images.length;i+=3) rows.push([0,1,2].map(j=>images[i+j]||'<w:p/>'))
    body+=table([33,34,33],rows,true)
  }
  body+=heading('巡检结果')+table([23,22,55],[['巡检项目','状态','分析说明'],...d.results])+
    heading('视频汇总')+table([28,13,11,11,14,13,10],[sourceHeaders,...d.sources])+
    d.settings.map(s=>paragraph(s,'Note')).join('')
  if (d.rows.length) body+=heading('轨迹核查明细')+table([13,26,15,14,12,20],[reviewHeaders,...d.rows])
  zip.file('word/document.xml',xml+'<w:document xmlns:w="'+word+'" xmlns:r="'+rel+'" xmlns:wp="'+drawing+
    '/wordprocessingDrawing" xmlns:a="'+drawing+'/main" xmlns:pic="'+drawing+'/picture"><w:body>'+body+
    '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="900" w:right="960" w:bottom="900" w:left="960" w:header="450" w:footer="450" w:gutter="0"/></w:sectPr></w:body></w:document>')
  const blob=await zip.generateAsync({type:'blob',compression:'DEFLATE',mimeType:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'})
  const link=document.createElement('a')
  link.href=URL.createObjectURL(blob)
  link.download='无人机巡检报告-'+detected.replace(/\D/g,'')+'.docx'
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),5000)
}
