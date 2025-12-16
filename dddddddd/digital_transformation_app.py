import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 设置页面标题
st.title('企业数字化转型指数查询系统')

# 加载Excel数据
def load_data():
    try:
        # 读取Excel文件
        df = pd.read_excel('两版合并后的年报数据_完整版.xlsx')
        return df
    except Exception as e:
        st.error(f"加载数据失败: {e}")
        return None

# 加载数据
df = load_data()

if df is not None:
    # 显示数据预览
    st.subheader('数据预览')
    st.dataframe(df.head())
    
    # 获取唯一的股票代码和年份
    stock_codes = df['股票代码'].unique().tolist()
    years = df['年份'].unique().tolist()
    
    # 排序
    years.sort()
    
    # 用户输入
    st.subheader('查询参数')
    selected_stock = st.selectbox('选择股票代码', stock_codes)
    selected_year = st.selectbox('选择年份', years)
    
    # 查询数据
    st.subheader('查询结果')
    # 按股票代码过滤
    stock_data = df[df['股票代码'] == selected_stock]
    
    # 显示该股票的基本信息
    if not stock_data.empty:
        # 获取企业名称
        company_name = stock_data['企业名称'].iloc[0]
        st.write(f"企业名称: {company_name}")
        st.write(f"股票代码: {selected_stock}")
        
        # 获取指定年份的数据
        year_data = stock_data[stock_data['年份'] == selected_year]
        if not year_data.empty:
            # 假设数字化转型指数列名为'数字化转型指数'
            if '数字化转型指数' in year_data.columns:
                index_value = year_data['数字化转型指数'].iloc[0]
                st.write(f"{selected_year}年数字化转型指数: {index_value}")
            else:
                st.warning("未找到'数字化转型指数'列")
        else:
            st.warning(f"未找到{selected_stock}在{selected_year}年的数据")
    else:
        st.warning(f"未找到股票代码{selected_stock}的数据")
    
    # 可视化该股票历年的数字化转型指数
    st.subheader('历年数字化转型指数趋势')
    if '数字化转型指数' in stock_data.columns:
        # 按年份排序
        stock_data_sorted = stock_data.sort_values('年份')
        
        # 创建折线图
        plt.figure(figsize=(10, 6))
        plt.plot(stock_data_sorted['年份'], stock_data_sorted['数字化转型指数'], marker='o', linestyle='-', color='blue')
        plt.title(f'{company_name}({selected_stock})历年数字化转型指数')
        plt.xlabel('年份')
        plt.ylabel('数字化转型指数')
        plt.grid(True)
        
        # 在Streamlit中显示图表
        st.pyplot(plt)
    else:
        st.warning("未找到'数字化转型指数'列，无法生成趋势图")
else:
    st.error("数据加载失败，请检查Excel文件")