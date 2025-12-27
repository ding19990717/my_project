import streamlit as st
from datetime import datetime
st.set_page_config(page_title="作品添加器",layout="wide")

if "projects" not in st.session_state:
    st.session_state.projects = []


if "confirm_clear" not in st.session_state:
    st.session_state.confirm_clear = False

if "do_clear" not in st.session_state:
    st.session_state.do_clear = False

#保存后清空输入框
defaults = {
    "name": "",
    "desc": "",
    "difficulty": "1",
    "category": "小游戏",
    "tags": [],
    "is_public": True,
    "score": 80,
    "minutes": 30,
}

for k,v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def validate_project(p):
    problems = []
    if not p["作品名"]:
        problems.append("作品名不能为空")

    if len(p["作品名"]) > 20:
        problems.append("作品名太长，少于20字")

    return problems


def clear_inputs():
    """保存成功后清空输入框（重置为默认值）"""
    for k, v in defaults.items():
        st.session_state[k] = v


# ✅ 一定要在任何 widget 出现之前执行
if st.session_state.do_clear:
    clear_inputs()
    st.session_state.do_clear = False

st.title("作品添加器")


with st.sidebar:
    st.header("控制面板")
    name = st.text_input("作品名",placeholder="例如文本统计器",key="name")
    desc = st.text_area("作品介绍",placeholder="用两到三句话介绍你的作品吧",key="desc")
    difficulty = st.selectbox("难度",["1","2","3"],key="difficulty")
    category = st.radio("类型",["小游戏","工具","其他"],key="category")
    tags = st.multiselect("标签",["python","flask","api"],key="tags")
    is_public = st.checkbox("公开展示",value=True,key="is_public")
    score = st.slider("自我评分",0,100,80,key="score")
    minutes = st.number_input("预计完成时间",min_value=5,max_value=300,step=5,key="minutes")

    st.divider()

    col_save,col_clear = st.columns(2)
    save_clicked = col_save.button("保存",use_container_width=True)
    clear_clicked = col_clear.button("清空",use_container_width=True)




current_project = {
    "作品名": (st.session_state.name or "").strip(),
    "作品介绍": (st.session_state.desc or "").strip(),
    "难度": st.session_state.difficulty,
    "类型": st.session_state.category,
    "标签": st.session_state.tags,
    "公开": st.session_state.is_public,
    "评分": int(st.session_state.score),
    "用时(分钟)": int(st.session_state.minutes),
    "保存时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
}



#清空逻辑
if clear_clicked:
    if len(st.session_state.projects) == 0:
        st.info("本来就是空的")
    else:
        st.session_state.confirm_clear = True

if st.session_state.confirm_clear:
    st.warning("你确定要清空作品库嘛")
    c1,c2 = st.columns(2)
    if c1.button("我确定，清空",use_container_width=True):
        st.session_state.projects = []
        st.session_state.confirm_clear = False
        st.success("已清空作品库 ✅")
    if c2.button("取消",use_container_width=True):
        st.session_state.confirm_clear = False
        st.info("已取消清空")


# 保存逻辑（最终正确版）
if save_clicked:
    problems = validate_project(current_project)
    if problems:
        st.error("❌ 保存失败，请先解决以下问题：")
        for msg in problems:
            st.write("•", msg)
    else:
        # 1. 先保存作品
        st.session_state.projects.append(current_project)
        st.success(f"✅ 已保存：《{current_project['作品名']}》")
        st.info("正在清空输入框，准备添加下一个作品...")

        st.session_state.do_clear = True
        st.rerun()
    

left,right = st.columns([2,1])
with left:
    st.subheader("左侧填写，右侧实时更新")
    title_text = current_project["作品名"] if current_project["作品名"] else "还没写名字"
    st.write(current_project["作品介绍"] if current_project["作品介绍"] else "还没写介绍") 

with right:
    st.subheader("当前状态面板")
    st.metric("作品库数量",len(st.session_state.projects))

st.divider()

tab1,tab2,tab3 = st.tabs(["预览卡片","作品库","数据"])
with tab1:
    st.subheader("作品卡片")
    if title_text == "还没写名字":
        st.warning("先写名字")
    else:
        st.success(f"《{title_text}》")
        st.write(current_project["作品介绍"] if current_project["作品介绍"] else "没有介绍")

with tab2:
    st.subheader("我的作品库")
    if len(st.session_state.projects) == 0:
        st.info("作品库还是空的，去添加一个作品吧")
    else:
        table_rows = []
        for i in st.session_state.projects:
            table_rows.append({
                    "作品名":i["作品名"],
                    "难度":i["难度"]
                })
        st.dataframe(table_rows,use_container_width=True)
        st.divider()

        names = [p["作品名"] for p in st.session_state.projects]
        selected = st.selectbox("选择作品查看详情",names)
        chosen = next(p for p in st.session_state.projects if p["作品名"] == selected) 
        st.markdown(f"### 🔎 详情：{chosen['作品名']}")
        st.write(chosen["作品介绍"] if chosen["作品介绍"] else "（没有介绍）")


with tab3:
    st.subheader("🧾 当前填写的数据（JSON）")
    st.json(current_project)

    st.subheader("🧾 作品库数据(JSON)")
    st.json(st.session_state.projects)