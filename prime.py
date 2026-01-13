import numpy as np
import matplotlib.pyplot as plt
from types import SimpleNamespace
import os
import sys

# 设置显示选项
# 设置浮点数显示时的精度（小数位数），显示最多5位小数
# 抑制科学计数法显示
np.set_printoptions(precision=5, suppress=True)

n = 100
max_num = 10000

dirs = SimpleNamespace(
    data_folder = "data",
    figures_folder = "figures",
)

isPrime_vector_file_name = os.path.join(dirs.data_folder, "isPrime_vector.npy")
product_matrix_file_name = os.path.join(dirs.data_folder, "product_matrix.npy")
prime_scatter_file_name = os.path.join(dirs.figures_folder, "prime_scatter.png")
prime_density_figure_file_name = os.path.join(dirs.figures_folder, "prime_density.png")

######################################### 1. 生成三角形阵列 #####################################################
def product_Matrix():
    print("1. 生成三角形阵列...")
    # product_matrix_file_name += ".npy"

    product_matrix = np.zeros((n, n))
    
    for i in range(1, n+1):
        for j in range(1, i+1):
            product_matrix[i-1, j-1] = i * j
    
    np.save(product_matrix_file_name, product_matrix)
    
    # 显示前5行
    # print("前5行:")
    # print(newf_matrix[:5, :5])
    # print()


######################################### 2. 生成布尔素数数组 #####################################################
def is_Prime():
    is_prime = np.ones(max_num, dtype=bool)
    is_prime[0] = False  # 1不是素数（索引0对应数字1）

    # 使用筛法求素数
    for p in range(2, int(np.sqrt(max_num)) + 1):
        if is_prime[p-1]:
            # 将p的倍数标记为非素数
            start = p * p
            is_prime[start-1:max_num:p] = False

    np.save(isPrime_vector_file_name, is_prime)

    # 绘制散点图
    plt.figure(figsize=(10, 4))
    plt.scatter(range(1, max_num+1), is_prime, s=1, c=is_prime, cmap='viridis')
    plt.colorbar(label='count')
    plt.xlabel('numbers')
    plt.ylabel('f_input_num')
    plt.title('How many inputs through f to each number')
    plt.savefig(prime_scatter_file_name, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # 统计信息
    prime_count = np.sum(is_prime)
    print(f"1~10000中共有 {prime_count} 个素数\n")


######################################### 3. 生成素数比例折线图 #####################################################
def prime_Density():
    print("3. 生成素数比例数组...")
    
    # 加载数据文件
    is_prime = load_is_prime()

    # 预计算索引
    numbers = np.arange(1, max_num + 1, dtype=np.int32)

    cumulative = np.cumsum(is_prime)
    prime_density = cumulative / numbers
    
    # 绘制素数密度变化图
    plt.figure(figsize=(10, 6))
    # plt.plot(range(1, max_num+1), prime_density, 'b-', linewidth=1.5)
    plt.plot(numbers, prime_density, linewidth=1.5, label="prime_density")
    plt.xlabel('numbers')
    plt.ylabel('density')
    plt.title('Density of prime numbers among the first n numbers')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # 标记一些特定点
    sample_points = [10, 100, 1000, 10000]
    for k in sample_points:
        plt.plot(k, prime_density[k-1], 'ro', markersize=8, linewidth=2)
        plt.text(k, prime_density[k-1] + 0.01, f'b={k}\n{prime_density[k-1]:.4f}',
                fontsize=9, ha='center')
    plt.savefig(prime_density_figure_file_name, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # 打印特定点的值
    print("特定b值的素数比例:")
    print(f"b=10: {prime_density[9]:.4f}")
    print(f"b=100: {prime_density[99]:.4f}")
    print(f"b=1000: {prime_density[999]:.4f}")
    print(f"b=10000: {prime_density[9999]:.4f}\n")

    
######################################### end. 生成1~10000的全部素数数组 #####################################################
def all_Primes():
    print("4. 生成1~10000的全部素数数组...")

    # 加载数据文件
    is_prime = load_is_prime()
    
    primes = np.where(is_prime)[0] + 1  # 索引转回实际数字
    
    # 显示前20个和后20个素数
    print("前20个素数:")
    print(' '.join(f'{p:5d}' for p in primes[:20]))
    print()
    
    print("最后20个素数:")
    print(' '.join(f'{p:5d}' for p in primes[-20:]))
    print()
    
    print(f"素数总数: {len(primes)}\n")
    
    # 返回结果
    # return {
    #     'product_matrix': product_matrix,
    #     'is_prime': is_prime,
    #     'prime_density': prime_density,
    #     'all_primes': primes,
    #     'new_times': new_times
    # }


######################################### 工具函数 #####################################################
def load_product_matrix():
    # 加载数据文件
    if not os.path.exists(product_matrix_file_name):
        # 输出错误信息到stderr并退出
        sys.stderr.write(f"错误: 文件 '{product_matrix_file_name}' 不存在，请先运行 product_Matrix()\n")
        sys.exit(1)  # 非0退出码表示错误
    return np.load(product_matrix_file_name)

def load_is_prime():
    # 加载数据文件
    if not os.path.exists(isPrime_vector_file_name):
        # 输出错误信息到stderr并退出
        sys.stderr.write(f"错误: 文件 '{isPrime_vector_file_name}' 不存在，请先运行 is_Prime()\n")
        sys.exit(1)  # 非0退出码表示错误
    return np.load(isPrime_vector_file_name)

def load_prime_density():
    return np.cumsum(load_is_prime()) / np.arange(1, max_num + 1, dtype=np.int32)


######################################### __main__ #####################################################
def prime():
    for name, dir in vars(dirs).items():
        if not os.path.exists(dir):
            os.makedirs(dir, exist_ok=True)

    product_Matrix()
    is_Prime()
    prime_Density()
    all_Primes()

if __name__ == "__main__":
    prime()