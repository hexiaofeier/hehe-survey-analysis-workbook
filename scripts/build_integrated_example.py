"""Build the current synthetic example; never reads private samples.

Python 3.10+ with lxml, Node.js and @oai/artifact-tool are needed to rebuild the XLSX.
Set ARTIFACT_TOOL_NODE_MODULES to a node_modules directory containing that package.
The bundled XLSX needs none of these tools to read or edit in Excel.
Run: python scripts/build_integrated_example.py
The independent release validator needs Python's standard library only.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import importlib.util
import json
import os
import posixpath
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'examples/integrated-workbook'
PALETTE = ['244C66', 'B73F42', '8FA27E', 'CBB580', '8AA6B8']
FONT = '微软雅黑'
NS = {'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'c':'http://schemas.openxmlformats.org/drawingml/2006/chart',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'd':'http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing'}
for prefix, uri in NS.items(): ET.register_namespace(prefix, uri)


def col(n):
    result = ''
    while n:
        n, r = divmod(n-1, 26)
        result = chr(65+r) + result
    return result


def load_analysis():
    spec = importlib.util.spec_from_file_location('synthetic_analysis', ROOT/'scripts/analyze_example.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, module.analyze()


def payload():
    module, data = load_analysis()
    look = {r['id']:r for r in data['results']}
    sheets = ['阅读与导航','分析方案','数据分析结论','总数据表','总体图表','按养宠情况比较','按使用频率比较','计算人数','图表引用数据']
    p = {'sheets':sheets, 'cells':[], 'charts':[], 'blocks':[], 'links':[], 'map':[]}
    def cell(sheet, addr, value=None, formula=None, fmt=None, style=None):
        p['cells'].append({'sheet':sheet,'cell':addr,'value':value,'formula':formula,'format':fmt,'style':style})
    def line(sheet, row, values, style=None):
        for i, v in enumerate(values, 1): cell(sheet,f'{col(i)}{row}',v,style=style)
    for si, s in enumerate(sheets):
        if si < 3:
            cell(s,'A2',{'阅读与导航':'扫地机器人使用体验与新品兴趣','分析方案':'研究问题、重要维度与统计口径','数据分析结论':'养宠差异与新品体验的主要发现'}[s],style='title')
    line('阅读与导航',4,['120条教学合成记录，未加权；全量纳入，逐题按有效回答计算。'])
    line('阅读与导航',6,['阅读顺序','内容','入口'], 'header')
    nav = [('分析方案','研究问题、分组与计算口径','A2'),('数据分析结论','核心发现与业务建议','A2'),('总数据表','9道题的总体与五个人群结果','A1'),('总体图表','总体分布与推荐结构','A1'),('按养宠情况比较','养宠家庭与无宠家庭的完整对照','A1'),('按使用频率比较','每周1—2天、3—4天、5—7天的完整对照','A1')]
    for r,(s,desc,addr) in enumerate(nav,7):
        line('阅读与导航',r,[s,desc,'查看'])
        p['links'].append({'sheet':'阅读与导航','cell':f'C{r}','target':f"'{s}'!{addr}"})
    line('阅读与导航',15,['本示例采用公开CSV中的SIM记录，不代表真实消费者调查。'])
    line('阅读与导航',17,['编辑与更新','总表比例、评分及类别均为可追溯结果；图表通过隐藏辅助公式引用总表。'])
    line('阅读与导航',18,['查看后台','在Excel中取消隐藏“计算人数”和“图表引用数据”可查看计算与引用。'])
    line('阅读与导航',19,['更新统计','样本、分子或分母变化先重跑统计；不能只改图表缓存。'])
    line('阅读与导航',20,['更新图表','编辑总表后先用Excel重算保存，再按示例README执行刷新脚本同步降序与缓存。'])
    line('阅读与导航',22,['题号','题目','总表','总体图','养宠比较','频率比较'], 'header')
    plan = [
        ['研究目的','演示如何从扫地机器人问卷中识别使用问题、人群差异及新品体验变化。'],
        ['主要维度一','养宠情况：养宠家庭、无宠家庭。用于比较毛发清洁、维护负担与评价差异。'],
        ['主要维度二','使用频率：每周1—2天、3—4天、5—7天。用于比较使用强度相关的问题与评价。'],
        ['题目覆盖','Q1—Q9均保留总体和五个人群结果；分组题自身的交叉分布也保留。'],
        ['样本口径','120条合成记录全部纳入。19条存在部分题目缺答，保留原值，按题目有效回答计算。'],
        ['单选及评分','各组内部百分比；有序选项按问卷顺序。评分同时保留均值、TOP2及实际样本量。'],
        ['多选问题','Q3仅以明确作答者为分母；选项总计可以超过100%。总体及各组图分别降序，同值按原选项先后。'],
        ['售后满意度','Q6仅有联系售后且实际评分者进入分母；未联系售后的空白为不适用。'],
        ['推荐指标','Q7采用0—10分题。NPS=9—10分推荐者比例−0—6分贬损者比例，单位为分。'],
        ['配对比较','体验前后TOP2比较只使用前后均作答的114人；不把两次独立有效人数混用。'],
        ['推断范围','合成数据用于展示统计、制图和交付功能；正文中的差异均为样本内观察。'],
        ['方法与权重','未加权。仅对预先设定的体验前后TOP2变化作一项配对检验，其余比较保留描述性差异。'],
    ]
    for r, v in enumerate(plan,5): line('分析方案',r,v)
    # Counts own the calculations; visible output links to them once.
    line('计算人数',1,['结果ID','题号','分组','选项','指标','分子','有效人数','计算结果'], 'header')
    for r,item in enumerate(data['results'],2):
        line('计算人数',r,[item['id'],item['qid'],item['group'],item['option'],item['metric'],item['numerator'],item['base']])
        mult='*100' if item['metric']=='nps' else ''
        cell('计算人数',f'H{r}',formula=f'=IFERROR(F{r}/G{r}{mult},"—")')
        item['count_row']=r
    # One visible total table. Modules and per-question headers repeat only locally.
    row = 1
    result_locations = {}
    base_locations = {}
    groups = ['总计','养宠家庭','无宠家庭','每周1—2天','每周3—4天','每周5—7天']
    modules = []
    last_module = None
    for block in data['blocks']:
        qid=block['qid']
        if block['sheet'] != last_module:
            last_module=block['sheet']; modules.append((row,last_module))
            line('总数据表',row,[f'{len(modules)} {last_module}']+['']*7,'module'); row+=1
        start=row
        line('总数据表',row,['题目','选项']+groups,'header'); row+=1
        qstart=row
        option_rows=[]
        for offset, item in enumerate(block['rows']):
            label=item['label']; metric=item['metric']
            cell('总数据表',f'A{row}',f"{qid} {block['title']}" if offset==0 else '')
            cell('总数据表',f'B{row}',label,style='summary' if metric!='proportion' else None)
            if metric=='proportion':option_rows.append(row)
            for gi, rid in enumerate(item['ids']):
                calc_row=look[rid]['count_row']; addr=f'{col(gi+3)}{row}'
                cell('总数据表',addr,formula=f"='计算人数'!H{calc_row}",fmt='0.00' if metric=='mean' else ('0.0' if metric=='nps' else '0.0%'),style='summary' if metric!='proportion' else None)
                result_locations[(qid,gi,label,metric)]=addr
                p['map'].append({'id':rid,'qid':qid,'group':look[rid]['group'],'metric':metric,'option':label,'location':f'总数据表!{addr}'})
            row+=1
        if block['kind']=='nps':
            for label, scores in [('贬损者（0—6分）',range(7)),('中立者（7—8分）',[7,8]),('推荐者（9—10分）',[9,10])]:
                cell('总数据表',f'B{row}',label,style='summary')
                for gi in range(6):
                    refs=[result_locations[(qid,gi,f'{score}分','proportion')] for score in scores]
                    addr=f'{col(gi+3)}{row}'
                    cell('总数据表',addr,formula='=SUM('+','.join(refs)+')',fmt='0.0%',style='summary')
                    result_locations[(qid,gi,label,'structure')]=addr
                row+=1
        cell('总数据表',f'B{row}','总计',style='summary')
        for gi in range(6):
            c=col(gi+3)
            cell('总数据表',f'{c}{row}',formula=f'=SUM({c}{option_rows[0]}:{c}{option_rows[-1]})',fmt='0.0%',style='summary')
        row+=1
        cell('总数据表',f'B{row}','样本量',style='summary')
        for gi in range(6):
            rid=block['rows'][0]['ids'][gi]
            cell('总数据表',f'{col(gi+3)}{row}',formula=f"='计算人数'!G{look[rid]['count_row']}",fmt='0',style='summary')
            base_locations[(qid,gi)]=f'{col(gi+3)}{row}'
        p['blocks'].append({'sheet':'总数据表','start':start,'end':row,'first':qstart,'qid':qid})
        block['table_anchor']=f'A{qstart}';block['option_rows']=option_rows
        row+=2
    p['modules']=modules
    # Descriptive findings are linked to their source ranges rather than an index sheet.
    findings = [
      ['养宠家庭的毛发缠绕问题更突出','Q3养宠家庭71.9%，无宠家庭24.6%，相差47.4个百分点；两组有效人数均为57人。优先检查毛发清理能力和维护步骤。','Q3'],
      ['新品体验后的高兴趣比例提高','同一批114名体验者中，兴趣4—5分比例由27.2%提高到52.6%，增加25.4个百分点。应继续检查体验后的实际购买及持续使用。','Q8'],
      ['售后评价仅代表已联系售后的人','30人联系过售后，其中28人回答服务评分。不能把这28人的评价直接视为所有120人的服务体验。','Q6'],
      ['不同使用频率的人群有不同使用负担','Q3毛发缠绕比例从每周1—2天组的36.7%到5—7天组的59.5%。使用强度与养宠情况可能同时影响结果，下一轮可继续交叉核对。','Q3'],
    ]
    for r,(title,body,qid) in enumerate(findings,6):
        line('数据分析结论',r,[title,body,'查看统计'])
        block=next(b for b in data['blocks'] if b['qid']==qid)
        p['links'].append({'sheet':'数据分析结论','cell':f'C{r}','target':f"'总数据表'!{block['table_anchor']}"})
    line('数据分析结论',12,['样本说明','本页数字均来自120条教学合成记录。样本内差异用于演示，不推及真实消费者。'])
    line('数据分析结论',14,['配对变化','有效配对114人，31人从非TOP2转入TOP2，2人反向变化。95%差值近似区间16.7—34.2个百分点。'])
    # Full chart selection, one chart family per actual reading task.
    chart_rows={s:5 for s in sheets[4:7]}
    for s in chart_rows:
        cell(s,'A1',s,style='title');cell(s,'A2','120条教学合成记录；未加权。图内标注逐题实际有效人数。')
        p['links'].append({'sheet':s,'cell':'M2','target':"'阅读与导航'!A2"})
        cell(s,'M2','返回导航')
    helper_row=1
    def add_chart(block, target_sheet, gis, style, title_suffix='', group_index=None):
        nonlocal helper_row
        qid=block['qid']; options=module.QUESTIONS[int(qid[1:])-1][3]
        entries=[]
        base_labels=[]
        for gi in gis:base_labels.append(f"{data['groups'][gi]}n={block['bases'][gi]}")
        title=f"{qid} {block['title'].replace('？','').replace('（多选）','')}\n{title_suffix or ('总体' if gis==[0] else target_sheet.replace('按','').replace('比较',''))}\n样本量：{'；'.join(base_labels)}；单位：%；未加权\n来源：教学合成机器人问卷；时期：synthetic-v1"
        if style=='structure':
            cats=[data['groups'][gi] for gi in gis]
            labels=[label for code,label in options]
            series_names=labels
            series_colors=[PALETTE[1],PALETTE[3],PALETTE[4],PALETTE[2],PALETTE[0]]
            if block['kind']=='nps':
                labels=['贬损者（0—6分）','中立者（7—8分）','推荐者（9—10分）']
                series_names=labels;series_colors=[PALETTE[1],PALETTE[4],PALETTE[0]]
            for si,label in enumerate(labels):
                vals=[];catrefs=[]
                for gi in gis:
                    metric='structure' if block['kind']=='nps' else 'proportion'
                    vals.append(result_locations[(qid,gi,label,metric)])
                    # Group names remain linked to the corresponding header.
                    catrefs.append(f'{col(gi+3)}{next(b["start"] for b in p["blocks"] if b["qid"]==qid)}')
                entries.append({'name':label,'source_cells':vals,'category_cells':catrefs,'color':series_colors[si]})
        else:
            labels=[label for code,label in options]
            idx=list(range(len(labels)))
            if block['kind']=='multi':
                gi=gis[0]
                idx.sort(key=lambda i:(-look[block['rows'][i]['ids'][gi]]['result'],i))
            for si,gi in enumerate(gis):
                group= data['groups'][gi]
                entries.append({'name':group,'source_cells':[result_locations[(qid,gi,labels[i],'proportion')] for i in idx],
                                'category_cells':[f'B{block["option_rows"][i]}' for i in idx],
                                'original_indices':idx,
                                'color': PALETTE[0] if gi==0 else PALETTE[(gi-1) if gi<3 else (gi-3)]})
        r=chart_rows[target_sheet]
        chart_rows[target_sheet]+=29
        p['links'].append({'sheet':target_sheet,'cell':f'M{r}','target':f"'总数据表'!{block['table_anchor']}"})
        cell(target_sheet,f'M{r}','查看数据')
        count=len(entries[0]['source_cells'])
        header=["选项"]+[e['name'] for e in entries]
        line('图表引用数据',helper_row,header)
        manifests=[]
        for i in range(count):
            cell('图表引用数据',f'A{helper_row+1+i}',formula=f"='总数据表'!{entries[0]['category_cells'][i]}")
        for si,e in enumerate(entries):
            links=[];catlinks=[]
            for i,(source,cat_source) in enumerate(zip(e['source_cells'],e['category_cells'])):
                hc=f'{col(si+2)}{helper_row+1+i}'; ac=f'A{helper_row+1+i}'
                cell('图表引用数据',hc,formula=f"='总数据表'!{source}",fmt='0.0%')
                original=e.get('original_indices',list(range(count)))[i]
                links.append({'helper_cell':hc,'source_sheet':'总数据表','source_cell':source,'original_index':original})
                catlinks.append({'helper_cell':ac,'source_sheet':'总数据表','source_cell':cat_source,'original_index':original})
            manifests.append({'name':e['name'],'helper_sheet':'图表引用数据','links':links,'category_links':catlinks})
        chart={'question':qid,'sheet':target_sheet,'anchor':f'A{r}','end':f'M{r+26}',
               'range':f'A{helper_row}:{col(len(entries)+1)}{helper_row+count}',
               'title':title,'style':style,'colors':[e['color'] for e in entries],
               'sort_mode':'group_descending' if block['kind']=='multi' else 'original',
               'axis_group':f'{qid}|{target_sheet}|proportion','axis_domain':'proportion','axis_limits':[0,1],
               'series':manifests,'reading_task': {'structure':'比较评分或推荐结构','doughnut':'查看少量互斥类别构成','column':'比较有序类别比例','bar':'比较多选项选择比例'}[style]}
        p['charts'].append(chart)
        helper_row+=count+3
        return r
    for bi, block in enumerate(data['blocks']):
        kind=block['kind']; qid=block['qid']
        base_style='structure' if kind in ('scale','nps') else ('bar' if kind=='multi' else ('doughnut' if qid in ('Q1','Q5') else 'column'))
        targets=[]
        targets.append(add_chart(block,'总体图表',[0],base_style))
        for s,gis in [('按养宠情况比较',[1,2]),('按使用频率比较',[3,4,5])]:
            first=None
            if kind=='multi':
                for gi in gis:
                    loc=add_chart(block,s,[gi],'bar',data['groups'][gi])
                    if first is None:first=loc
            else:
                first=add_chart(block,s,gis,'structure' if kind in ('scale','nps') else 'column')
            targets.append(first)
        navrow=23+bi
        line('阅读与导航',navrow,[qid,block['title'],'查看结果','查看图表','查看图表','查看图表'])
        for ci, target in [(3,('总数据表',block['table_anchor'])),(4,('总体图表',f'A{targets[0]}')),(5,('按养宠情况比较',f'A{targets[1]}')),(6,('按使用频率比较',f'A{targets[2]}'))]:
            p['links'].append({'sheet':'阅读与导航','cell':f'{col(ci)}{navrow}','target':f"'{target[0]}'!{target[1]}"})
    p['last_rows']={'总数据表':row,'图表引用数据':helper_row,**chart_rows}
    p['data']=data
    return p


JS = r'''
import fs from 'node:fs/promises';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';
const p=JSON.parse(await fs.readFile(process.argv[2],'utf8'));
const wb=Workbook.create(); const sheets={}; const font='微软雅黑';
for(const name of p.sheets){
 const s=wb.worksheets.add(name);sheets[name]=s;s.showGridLines=false;
 const end=p.last_rows[name] || (name==='计算人数'?309:36);
 const range=s.getRange(`A1:N${end}`);range.format.font={name:font,size:10,color:'#243746'};
 range.format.verticalAlignment='center';range.format.rowHeight=19;
 s.getRange(`A1:A${end}`).format.columnWidth=38;
 s.getRange(`B1:B${end}`).format.columnWidth=34;
 s.getRange(`C1:H${end}`).format.columnWidth=19;
 if(['阅读与导航','分析方案','数据分析结论'].includes(name)){
   s.getRange('B1:B36').format.columnWidth=name==='阅读与导航'?54:95;
   s.getRange('A1:H36').format.wrapText=true;
   s.getRange('A1:H36').format.rowHeight=38;
 }
 if(name.includes('图表')||name.includes('比较'))s.getRange(`A1:N${end}`).format.columnWidth=10;
 s.tabColor=name==='总数据表'?'#B73F42':'#244C66';
}
for(const x of p.cells){
 const s=sheets[x.sheet],r=s.getRange(x.cell);
 if(x.formula)r.formulas=[[x.formula]];else r.values=[[x.value]];
 if(x.format)r.setNumberFormat(x.format);
 if(x.style==='title'){r.format.font={name:font,size:18,bold:true,color:'#244C66'};r.format.rowHeight=30;}
 if(x.style==='header'){r.format.fill='#B73F42';r.format.font={name:font,size:10,bold:true,color:'#FFFFFF'};r.format.rowHeight=32;r.format.wrapText=true;}
 if(x.style==='module'){r.format.fill='#244C66';r.format.font={name:font,size:20,bold:true,color:'#FFFFFF'};r.format.rowHeight=36;}
 if(x.style==='summary'){r.format.fill='#F2F2F2';r.format.font={name:font,size:10,bold:true,color:'#243746'};}
}
for(const name of ['阅读与导航','分析方案','数据分析结论']){
 const s=sheets[name];s.getRange(name==='阅读与导航'?'A2:F2':'A2:C2').merge();
 s.getRange('A2').format.rowHeight=36;s.getRange('A2').format.wrapText=false;
}
sheets['阅读与导航'].getRange('A4:F4').merge();
sheets['阅读与导航'].getRange('A15:F15').merge();
for(const b of p.blocks){
 const s=sheets[b.sheet],r=s.getRange(`A${b.start}:H${b.end}`);
 r.format.borders={preset:'all',style:'thin',color:'#BFBFBF'};
 s.getRange(`A${b.first}`).format.wrapText=true;s.getRange(`A${b.first}`).format.verticalAlignment='top';
 s.getRange(`A${b.first}`).format.rowHeight=42;
 s.getRange(`C${b.first}:H${b.end}`).format.horizontalAlignment='right';
}
sheets['总数据表'].freezePanes.freezeColumns(2);
for(const item of p.charts){
 const s=sheets[item.sheet],source=sheets['图表引用数据'].getRange(item.range);
 const chart=s.charts.add(item.style==='doughnut'?'doughnut':'bar',source);
 chart.title=item.title;chart.titleTextStyle.typeface=font;chart.titleTextStyle.fontSize=13;
 chart.setPosition(item.anchor,item.end);
 chart.hasLegend=item.series.length>1 || item.style==='doughnut';
 chart.legend={position:'bottom',textStyle:{typeface:font,fontSize:12}};
 chart.xAxis={axisType:'textAxis',textStyle:{typeface:font,fontSize:12}};
 chart.yAxis={numberFormatCode:'0%',numberFormatSourceLinked:false,textStyle:{typeface:font,fontSize:11}};
 for(let i=0;i<chart.series.items.length;i++)chart.series.items[i].fill='#'+item.colors[i];
}
wb.recalculate();
const check=await wb.inspect({kind:'region',sheetId:'总数据表',range:'A1:H9',maxChars:1400});
console.log(check.ndjson);
const xlsx=await SpreadsheetFile.exportXlsx(wb);await xlsx.save(process.argv[3]);
// The published workbook is visually checked in native Excel after finalization.
process.exit(0);
'''


def xmlnode(tag, attrs=None): return ET.Element('{'+NS['c']+'}'+tag,attrs or {})


def patch_xlsx(p):
    path=OUT/'integrated-analysis.xlsx'
    with ZipFile(path) as z: files={n:z.read(n) for n in z.namelist()}
    wb=ET.fromstring(files['xl/workbook.xml'])
    views=wb.find('s:bookViews',NS)
    if views is None:
        views=ET.Element('{'+NS['s']+'}bookViews')
        ET.SubElement(views,'{'+NS['s']+'}workbookView',{'activeTab':'0','firstSheet':'0'})
        at=next((i for i,n in enumerate(wb) if n.tag.split('}')[-1]=='sheets'),len(wb));wb.insert(at,views)
    if views is not None:
        for v in views: v.set('activeTab','0');v.set('firstSheet','0')
    for s in wb.find('s:sheets',NS):
        if s.get('name') in ('计算人数','图表引用数据'):s.set('state','hidden')
    calc=wb.find('s:calcPr',NS)
    if calc is None:calc=ET.SubElement(wb,'{'+NS['s']+'}calcPr')
    calc.attrib.update({'calcMode':'autoNoTable','iterate':'1','iterateCount':'100','iterateDelta':'0.001','fullCalcOnLoad':'1'})
    files['xl/workbook.xml']=ET.tostring(wb,encoding='utf-8',xml_declaration=True)
    # Add navigation in valid worksheet schema order.
    for si,sname in enumerate(p['sheets'],1):
        part=f'xl/worksheets/sheet{si}.xml';root=ET.fromstring(files[part])
        sv=root.find('s:sheetViews/s:sheetView',NS)
        if sv is not None:
            sv.set('zoomScale','90');sv.set('tabSelected','1' if si==1 else '0')
            for selection in sv.findall('s:selection',NS): selection.set('activeCell','A1');selection.set('sqref','A1')
        links=[x for x in p['links'] if x['sheet']==sname]
        if links:
            hs=ET.Element('{'+NS['s']+'}hyperlinks')
            for x in links:ET.SubElement(hs,'{'+NS['s']+'}hyperlink',{'ref':x['cell'],'location':x['target'],'display':'查看'})
            # hyperlinks after validations/conditional formatting, before print settings.
            stop={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','drawing','legacyDrawing','extLst'}
            index=next((i for i,n in enumerate(root) if n.tag.split('}')[-1] in stop),len(root))
            root.insert(index,hs)
        files[part]=ET.tostring(root,encoding='utf-8',xml_declaration=True)
    # Locate chart parts by actual drawing relationships and anchors.
    def rels(part):
        rp=posixpath.join(posixpath.dirname(part),'_rels',posixpath.basename(part)+'.rels')
        if rp not in files:return {}
        return {n.get('Id'):(n.get('Target').lstrip('/') if n.get('Target').startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(part),n.get('Target')))) for n in ET.fromstring(files[rp]) if n.get('TargetMode')!='External'}
    chartparts=[]
    for si,sname in enumerate(p['sheets'],1):
        part=f'xl/worksheets/sheet{si}.xml';root=ET.fromstring(files[part]);rs=rels(part)
        for drawing in root.findall('s:drawing',NS):
            dp=rs[drawing.get('{'+NS['r']+'}id')];dr=ET.fromstring(files[dp]);drels=rels(dp)
            for anchor in dr:
                cn=anchor.find('.//c:chart',NS)
                if cn is None:continue
                cp=drels[cn.get('{'+NS['r']+'}id')]
                chartparts.append((sname,cp))
    manifests=[]
    queues={s:[c for c in p['charts'] if c['sheet']==s] for s in p['sheets']}
    for sname,part in chartparts:
        item=queues[sname].pop(0);item['chart_part']=part
        root=ET.fromstring(files[part]);plot=root.find('c:chart/c:plotArea',NS)
        parent=next(n for n in plot if n.tag.endswith('Chart'))
        if item['style']=='doughnut':
            parent.tag='{'+NS['c']+'}doughnutChart'
            hole=parent.find('c:holeSize',NS)
            if hole is None:hole=ET.SubElement(parent,'{'+NS['c']+'}holeSize',{'val':'58'})
        bar=parent.tag.endswith('barChart')
        if bar:
            parent.find('c:barDir',NS).set('val','bar' if item['style'] in ('bar','structure') else 'col')
            grouping=parent.find('c:grouping',NS)
            if grouping is None:grouping=xmlnode('grouping');parent.insert(1,grouping)
            grouping.set('val','percentStacked' if item['style']=='structure' else 'clustered')
            if item['style']=='structure':
                overlap=parent.find('c:overlap',NS)
                if overlap is None:
                    overlap=xmlnode('overlap');at=next((i for i,n in enumerate(parent) if n.tag.split('}')[-1] in ('serLines','axId','extLst')),len(parent));parent.insert(at,overlap)
                overlap.set('val','100')
        for series_index,ser in enumerate(parent.findall('c:ser',NS)):
            # Render percentages for every ordinary data label.
            old=ser.find('c:dLbls',NS)
            if old is not None:ser.remove(old)
            labels=xmlnode('dLbls')
            ET.SubElement(labels,'{'+NS['c']+'}numFmt',{'formatCode':'0.0%','sourceLinked':'0'})
            if item['style']=='structure':
                tx=ET.SubElement(labels,'{'+NS['c']+'}txPr');ET.SubElement(tx,'{'+NS['a']+'}bodyPr');ET.SubElement(tx,'{'+NS['a']+'}lstStyle')
                para=ET.SubElement(tx,'{'+NS['a']+'}p');pp=ET.SubElement(para,'{'+NS['a']+'}pPr');rp=ET.SubElement(pp,'{'+NS['a']+'}defRPr',{'sz':'1000'})
                fill=ET.SubElement(rp,'{'+NS['a']+'}solidFill');ET.SubElement(fill,'{'+NS['a']+'}srgbClr',{'val':'FFFFFF' if item['colors'][series_index] in ('244C66','B73F42') else '243746'})
            if bar:ET.SubElement(labels,'{'+NS['c']+'}dLblPos',{'val':'ctr' if item['style']=='structure' else 'outEnd'})
            ET.SubElement(labels,'{'+NS['c']+'}showLegendKey',{'val':'0'})
            ET.SubElement(labels,'{'+NS['c']+'}showVal',{'val':'1'})
            ET.SubElement(labels,'{'+NS['c']+'}showCatName',{'val':'0'})
            ET.SubElement(labels,'{'+NS['c']+'}showSerName',{'val':'0'})
            ET.SubElement(labels,'{'+NS['c']+'}showPercent',{'val':'0'})
            # Data labels go before trendline/cat/val to respect the series schema.
            j=next((i for i,n in enumerate(ser) if n.tag.split('}')[-1] in ('trendline','errBars','cat','val','smooth','extLst')),len(ser));ser.insert(j,labels)
        if item['style']=='doughnut':
            ser=parent.find('c:ser',NS)
            for i,color in enumerate(PALETTE[:len(item['series'][0]['links'])]):
                dpt=xmlnode('dPt');ET.SubElement(dpt,'{'+NS['c']+'}idx',{'val':str(i)})
                sp=ET.SubElement(dpt,'{'+NS['c']+'}spPr');sf=ET.SubElement(sp,'{'+NS['a']+'}solidFill');ET.SubElement(sf,'{'+NS['a']+'}srgbClr',{'val':color})
                j=next((i for i,n in enumerate(ser) if n.tag.split('}')[-1] in ('dLbls','cat','val','extLst')),len(ser));ser.insert(j,dpt)
        for axis in plot.findall('c:valAx',NS):
            scaling=axis.find('c:scaling',NS)
            for tag,val in [('min','0'),('max','1')]:
                n=scaling.find('c:'+tag,NS)
                if n is None:n=ET.SubElement(scaling,'{'+NS['c']+'}'+tag)
                n.set('val',val)
            delete=axis.find('c:delete',NS)
            if delete is None:delete=ET.SubElement(axis,'{'+NS['c']+'}delete')
            delete.set('val','1')
            for tag in ('majorGridlines','minorGridlines'):
                n=axis.find('c:'+tag,NS)
                if n is not None:axis.remove(n)
        for axis in plot.findall('c:catAx',NS):
            for tag in ('majorGridlines','minorGridlines'):
                n=axis.find('c:'+tag,NS)
                if n is not None:axis.remove(n)
        if item['style']=='bar':
            for axis in plot.findall('c:catAx',NS):
                orient=axis.find('c:scaling/c:orientation',NS)
                if orient is not None:orient.set('val','maxMin')
        tx=root.find('c:txPr',NS)
        if tx is None:
            tx=ET.SubElement(root,'{'+NS['c']+'}txPr')
            ET.SubElement(tx,'{'+NS['a']+'}bodyPr');ET.SubElement(tx,'{'+NS['a']+'}lstStyle')
            para=ET.SubElement(tx,'{'+NS['a']+'}p');pp=ET.SubElement(para,'{'+NS['a']+'}pPr')
            default=ET.SubElement(pp,'{'+NS['a']+'}defRPr',{'sz':'1000'})
            for tag in ('latin','ea','cs'):ET.SubElement(default,'{'+NS['a']+'}'+tag,{'typeface':FONT})
        visible=root.find('c:chart/c:plotVisOnly',NS)
        if visible is None:visible=ET.SubElement(root.find('c:chart',NS),'{'+NS['c']+'}plotVisOnly')
        visible.set('val','0')
        # Use one font family on chart text including dLbls.
        for node in root.findall('.//a:rPr',NS)+root.findall('.//a:defRPr',NS):
            for tag in ('latin','ea','cs'):
                n=node.find('a:'+tag,NS)
                if n is None:n=ET.SubElement(node,'{'+NS['a']+'}'+tag)
                n.set('typeface',FONT)
        files[part]=ET.tostring(root,encoding='utf-8',xml_declaration=True)
        manifests.append({k:v for k,v in item.items() if k not in ('title','end','range','colors')})
    with ZipFile(path,'w',ZIP_DEFLATED) as z:
        for name, content in files.items():z.writestr(name,content)
    (OUT/'chart-manifest.json').write_text(json.dumps({'charts':manifests},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (OUT/'result-map.json').write_text(json.dumps({'results':p['map']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return manifests


def documents(p):
    OUT.mkdir(parents=True,exist_ok=True)
    text='''# 扫地机器人使用体验与新品兴趣分析

本示例由120条教学合成记录计算，展示总体分析、重要人群比较、评分与推荐指标，以及体验前后的配对变化。

[下载综合Excel](integrated-analysis.xlsx) · [原始合成CSV](../robot-vacuum/responses.csv)

## 主要发现

养宠家庭的毛发缠绕问题更突出。回答使用问题的养宠家庭中，71.9%选择毛发缠绕；无宠家庭为24.6%，相差47.4个百分点。两组本题有效人数均为57人。围绕养宠场景改进产品时，应先检查毛发清理能力与日常维护步骤。见综合Excel“总数据表”Q3、“按养宠情况比较”Q3两组完整图。

同一批114名体验者中，新品购买兴趣达到4—5分的比例从体验前27.2%提高到体验后52.6%，增加25.4个百分点。31人转入高兴趣组，2人反向变化。同一批体验者在活动后表现出更高的购买兴趣，实际购买与持续使用仍需后续观察。见“总数据表”Q8、Q9。

## 总体与人群差异

本例重点比较养宠情况和使用频率，两套维度贯穿9道题目，覆盖画像、使用问题、满意度、售后和推荐等内容。

| 使用问题 | 总体 | 养宠家庭 | 无宠家庭 |
|---|---:|---:|---:|
| 毛发缠绕 | 48.2% | 71.9% | 24.6% |
| 边角清洁不净 | 37.7% | 40.4% | 35.1% |
| 噪音影响 | 21.1% | 19.3% | 22.8% |
| 清洗维护费时 | 34.2% | 49.1% | 19.3% |
| 样本量 | 114 | 57 | 57 |

每周使用1—2天的家庭中，36.7%遇到毛发缠绕；每周使用5—7天的家庭为59.5%。使用强度与养宠情况可能同时影响问题发生，进一步决策可同时交叉这两个条件，避免把所有差异都归因于使用频率。

图表库把普通单选的同维度各组放入同一张图，便于直接比较完整分布；多选问题则按每组分别作图，独立降序并保留共同刻度。评分使用等级结构图，推荐题使用贬损者、中立者和推荐者的构成图。

## 售后评价与有效人数

120条记录中，30人联系过售后，28人回答了服务评分。Q6仅以这28人的有效评价为分母。未联系售后者的空白属于不适用；已联系售后但未评分的2条属于缺答，均保留在原始样本中。

多选问题有6条未作答，有效人数为114人。比例按每组本题有效回答人数计算，不能统一除以120。推荐意愿保留0—10分原始分布，并按9—10分推荐者减0—6分贬损者计算NPS。

## 新品体验的配对变化

购买兴趣的前后比较只使用两次均作答的114人。配对差值的95%正态近似区间为16.7—34.2个百分点，预设的一项McNemar精确双侧检验p约为0.00000013。该检验使用同一人的变化，不将两次回答当作独立样本。

## 结果使用与下一步

优先围绕养宠家庭的毛发缠绕、清洗维护负担检查产品方案；同时在不同使用频率下比较实际表现。新品体验后的兴趣提高，可作为进一步观察实际购买和连续使用的起点。

这些数据全部为教学合成，不代表真实市场调查。样本内比较用于展示方法与交付形式。

## 附件与复跑

- [综合Excel：总数据表及全部图表](integrated-analysis.xlsx)
- [合成样本的检查与标记](../robot-vacuum/sample-review.xlsx)
- [原始合成CSV](../robot-vacuum/responses.csv)
- [示例说明与刷新方法](README.md)
'''
    (OUT/'analysis-report.md').write_text(text,encoding='utf-8')
    (OUT/'README.md').write_text('''# 当前综合Excel示例

输入为仓库原有的120条扫地机器人教学合成记录，ID为SIM001—SIM120。没有使用真实受访者或客户项目材料。

## 打开文件

- [综合Excel](integrated-analysis.xlsx)：阅读与导航默认打开，分析方案与结论在前，总数据表和图表在后。
- [研究分析文本](analysis-report.md)及[带左侧目录的HTML](analysis-report.html)。
- [全量样本标记](../robot-vacuum/sample-review.xlsx)沿用同一合成样本的检查结果。
- [原始CSV](../robot-vacuum/responses.csv)。

9道题均保留总体及养宠、使用频率两套维度。选项结果一行一个比例，样本量及评分指标保留在题底。后台计数和图表引用数据普通隐藏，可在Excel中取消隐藏检查。

## 更新图表

编辑总数据表的比例、评分或类别后，先用Excel重算并保存。按照实际安装位置运行：

```bash
python skills/hehe-user-quantitative-research/scripts/refresh_chart_library.py --input examples/integrated-workbook/integrated-analysis.xlsx --manifest examples/integrated-workbook/chart-manifest.json --output refreshed.xlsx --output-manifest refreshed-manifest.json
```

该刷新脚本需要`lxml`，更新当前总表所引用的类别、数值、同组刻度及单系列多选降序。更改人数、样本或分母时，先重新统计；刷新不替代统计计算。

## 复算与重建

```bash
python scripts/analyze_example.py --output recomputed
python scripts/validate_release.py
```

这两个命令只需Python标准库。`result-map.json`将306项逐题统计定位到当前总数据表，`chart-manifest.json`登记每张图的实际引用。

`scripts/build_integrated_example.py`是示例开发用重建器，需要Python的`lxml`、Node.js与`@oai/artifact-tool`，通过`ARTIFACT_TOOL_NODE_MODULES`指定所在node_modules目录。它仅读取公开合成CSV，不是处理任意问卷的通用一键程序。普通用户阅读、编辑这份Excel不需要安装上述开发依赖。
''',encoding='utf-8')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--module-path',type=Path,default=os.environ.get('ARTIFACT_TOOL_NODE_MODULES'));args=parser.parse_args()
    modulepath=args.module_path
    if modulepath is None or not (modulepath/'@oai/artifact-tool/package.json').is_file():
        parser.error('Set ARTIFACT_TOOL_NODE_MODULES to a node_modules directory containing @oai/artifact-tool.')
    OUT.mkdir(parents=True,exist_ok=True);p=payload();documents(p)
    with tempfile.TemporaryDirectory(prefix='public-uqr-example-') as tmp:
        tmp=Path(tmp);nm=tmp/'node_modules'
        if os.name=='nt':subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{str(nm).replace(chr(39),chr(39)*2)}' -Target '{str(modulepath).replace(chr(39),chr(39)*2)}' | Out-Null"],check=True)
        else:nm.symlink_to(modulepath,target_is_directory=True)
        try:
            (tmp/'build.mjs').write_text(JS,encoding='utf-8')
            (tmp/'payload.json').write_text(json.dumps(p,ensure_ascii=False),encoding='utf-8')
            subprocess.run(['node',str(tmp/'build.mjs'),str(tmp/'payload.json'),str(tmp/'author.xlsx'),str(tmp/'author-preview.png')],check=True)
            shutil.copyfile(tmp/'author.xlsx',OUT/'integrated-analysis.xlsx')
        finally:
            # Unlink the known temporary junction itself; never recurse into dependencies.
            if os.name=='nt' and nm.exists():os.rmdir(nm)
    manifests=patch_xlsx(p)
    # The refresh tool populates native category/value caches from saved formulas.
    refresh_dir=ROOT/'skills/hehe-user-quantitative-research/scripts'
    sys.path.insert(0,str(refresh_dir))
    from refresh_chart_library import refresh
    with tempfile.TemporaryDirectory(prefix='public-uqr-refresh-') as tmp:
        refreshed=Path(tmp)/'refreshed.xlsx';manifest=Path(tmp)/'manifest.json'
        refresh(OUT/'integrated-analysis.xlsx',refreshed,OUT/'chart-manifest.json',manifest)
        shutil.copyfile(refreshed,OUT/'integrated-analysis.xlsx')
        portable=json.loads(manifest.read_text(encoding='utf8'))
        portable['workbook']='integrated-analysis.xlsx'
        portable.pop('refresh',None)
        (OUT/'chart-manifest.json').write_text(json.dumps(portable,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    spec=importlib.util.spec_from_file_location('render_brief',ROOT/'skills/hehe-user-quantitative-research/scripts/render_brief.py')
    renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
    renderer.render(OUT/'analysis-report.md',OUT/'analysis-report.html',force=True)
    print(json.dumps({'result_count':len(p['map']),'charts':len(manifests),'sheets':len(p['sheets']),'synthetic':True},ensure_ascii=True))


if __name__=='__main__':main()
