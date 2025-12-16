import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 设置页面配置
st.set_page_config(
    page_title="企业数字化转型指数查询系统",
    page_icon="📊",
    layout="wide"
)

# 设置中文字体，确保图表中文显示正常
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题

# 设置页面标题
st.title('企业数字化转型指数查询系统')

# 加载Excel数据
@st.cache_data  # 缓存数据，提高加载速度
def load_data(file_path='两版合并后的年报数据_完整版.xlsx'):
    """加载并返回Excel数据"""
    try:
        # 读取Excel文件
        df = pd.read_excel(file_path)
        # 检查必要的列是否存在
        required_columns = ['股票代码', '年份', '企业名称', '数字化转型指数']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            st.error(f"数据缺少必要的列: {', '.join(missing_columns)}")
            return None
        
        # 确保股票代码为字符串，避免数字处理导致的问题
        df['股票代码'] = df['股票代码'].astype(str)
        return df
    except FileNotFoundError:
        st.error(f"未找到数据文件: {file_path}")
        return None
    except Exception as e:
        st.error(f"加载数据失败: {str(e)}")
        return None

# 加载数据
df = load_data()

if df is not None:
    # 显示数据预览（可折叠）
    with st.expander("数据预览", expanded=False):
        st.dataframe(df.head(10))
        st.write(f"共 {len(df)} 条记录")
    
    # 获取唯一的股票代码和年份并排序
    stock_codes = sorted(df['股票代码'].unique().tolist())
    years = sorted(df['年份'].unique().tolist())
    
    # 用户输入区域
    st.subheader('查询参数')
    col1, col2 = st.columns(2)
    with col1:
        selected_stock = st.selectbox('选择股票代码', stock_codes)
    with col2:
        selected_year = st.selectbox('选择年份', years)
    
    # 查询数据
    st.subheader('查询结果')
    # 按股票代码过滤
    stock_data = df[df['股票代码'] == selected_stock]
    
    # 显示该股票的基本信息
    if not stock_data.empty:
        # 获取企业名称
        company_name = stock_data['企业名称'].iloc[0]
        st.success(f"企业名称: {company_name}")
        st.info(f"股票代码: {selected_stock}")
        
        # 获取指定年份的数据
        year_data = stock_data[stock_data['年份'] == selected_year]
        if not year_data.empty:
            index_value = year_data['数字化转型指数'].iloc[0]
            # 美化指数显示
            st.metric(
                label=f"{selected_year}年数字化转型指数",
                value=f"{index_value:.2f}"
            )
        else:
            st.warning(f"未找到{selected_stock}在{selected_year}年的数据")
    else:
        st.warning(f"未找到股票代码{selected_stock}的数据")
    
    # 可视化该股票历年的数字化转型指数
    st.subheader('历年数字化转型指数趋势')
    if not stock_data.empty and '数字化转型指数' in stock_data.columns:
        # 按年份排序
        stock_data_sorted = stock_data.sort_values('年份')
        
        # 创建折线图
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(
            stock_data_sorted['年份'], 
            stock_data_sorted['数字化转型指数'], 
            marker='o', 
            linestyle='-', 
            color='royalblue',
            linewidth=2,
            markersize=6
        )
        
        # 添加数据标签
        for x, y in zip(stock_data_sorted['年份'], stock_data_sorted['数字化转型指数']):
            ax.text(x, y, f'{y:.2f}', fontsize=9, ha='right')
        
        ax.set_title(f'{company_name}({selected_stock})历年数字化转型指数', fontsize=14)
        ax.set_xlabel('年份', fontsize=12)
        ax.set_ylabel('数字化转型指数', fontsize=12)
        ax.grid(True, linestyle='--', alpha=0.7)
        ax.set_xticks(stock_data_sorted['年份'])  # 确保所有年份都显示
        plt.tight_layout()
        
        # 在Streamlit中显示图表
        st.pyplot(fig)
    else:
        st.warning("无法生成趋势图，请检查数据")
else:
    st.error("数据加载失败，请检查Excel文件是否存在且格式正确")
