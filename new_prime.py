import numpy as np
import matplotlib.pyplot as plt
from types import SimpleNamespace
import os
import sys
import argparse
from function_dispatcher import FunctionDispatcher
import prime
import new_functions

# 设置显示选项
# 设置浮点数显示时的精度（小数位数），显示最多5位小数
# 抑制科学计数法显示
np.set_printoptions(precision=5, suppress=True)

n = prime.n
max_num = prime.max_num

parent_dirs = prime.dirs
data_folder = parent_dirs.data_folder
figures_folder = parent_dirs.figures_folder

# 目录
dirs = SimpleNamespace(
    f_matrixes_folder = os.path.join(data_folder, "f_Matrixes"),
    appearTime_vectors_folder = os.path.join(data_folder, "appearTime_Vectors"),
    isTimes_vectors_folder = os.path.join(data_folder, "isTimes_Vectors"),
    scatters_folder = os.path.join(figures_folder, "scatters"),
    density_figures_folder = os.path.join(figures_folder, "densitys"),
    deviation_figures_folder = os.path.join(figures_folder, "deviations"),
    ratio_figures_folder = os.path.join(figures_folder, "ratios"),
)

# 文件后缀
f_matrix_file_suffix = ".npy"
appearTime_vector_file_suffix = ".npy"
isTimes_vectors_file_suffix = ".npz"
time_scatter_file_suffix = ".png"
density_figure_file_suffix = ".png"
deviation_figure_file_suffix = ".png"
ratio_figure_file_suffix = ".png"


######################################### 模拟乘法的函数 #####################################################
functions_map = new_functions.functions_map

now_function_index = 2
f = list(functions_map.values())[now_function_index]

######################################### 1. 生成输出矩阵 #####################################################
def f_Matrix():
    """
    生成输出矩阵
    参数：
    """
    print("1. 生成输出矩阵...")

    newf_matrix = np.zeros((n, n))
    
    for i in range(1, n+1):
        for j in range(1, n+1):
            newf_matrix[i-1, j-1] = f(i, j)
    
    # np.save(f_matrix_file_name, newf_matrix)
    save_f_matrix(newf_matrix)
    
    # 显示前5行
    # print("前5行:")
    # print(newf_matrix[:5, :5])
    # print()


######################################### 2. 计算每个数在结果矩阵中出现的次数 #####################################################
def appear_Times(time_scatter_file_name):
    """
    计算每个数在结果矩阵中出现的次数
    参数：
    time_scatter_file_name：散点图作为 .png 文件的存储位置位置（参数中无需包含文件后缀）
    """
    print("2. 计算每个数在结果矩阵中出现的次数...")
    time_scatter_file_name += time_scatter_file_suffix

    new_times = np.zeros(max_num, dtype=int)
    
    # 计算f函数的计数
    # newf_matrix = matrixes['newf_matrix']
    # max_ij = int((2*max_num - 1) / 3)

    for i in range(1, max_num + 1):
        for j in range(1, max_num + 1):
            pos = f(i,j)
            if pos > max_num:
                continue
            if pos == int(pos):
                new_times[int(pos)-1] += 1

    # np.save(appearTime_vector_file_name, new_times)
    # np.savez(isTimes_vectors_file_name,
    #         #  new_times = new_times,
    #          zero_time = (new_times == 0),
    #          one_time = (new_times == 1),
    #          zero_or_one_time = (new_times <= 1),
    #          two_time = (new_times ==2),
    #          zero_one_two_time = (new_times <= 2),
    #         )
    save_appearTime(new_times)
    save_isTimes({"zero_time" : (new_times == 0),
                  "one_time" : (new_times == 1),
                  "zero_or_one_time" : (new_times <= 1),
                  "two_time" : (new_times ==2),
                  "zero_one_two_time" : (new_times <= 2)})
    
    # 绘制散点图
    plt.figure(figsize=(10, 4))
    plt.scatter(range(1, max_num+1), new_times, s=1, c=new_times, cmap='viridis')
    plt.colorbar(label='count')
    plt.xlabel('numbers')
    plt.ylabel('f_input_num')
    plt.title('How many inputs through f to each number')
    plt.savefig(time_scatter_file_name, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()

    # 统计信息
    is_prime = prime.load_is_prime()
    prime_count = np.sum(is_prime)
    print(f"1~10000中共有 {prime_count} 个素数\n")
    print(f"1~10000中共有 {np.sum(new_times == 0)} 个数只对应f的零个输入\n")
    print(f"1~10000中共有 {np.sum(new_times == 1)} 个数只对应f的一个输入\n")
    print(f"1~10000中共有 {np.sum(new_times <= 1)} 个数对应f的大于一个输入\n")
    print(f"1~10000中共有 {np.sum(new_times <= 3)} 个数只对应f的两个输入\n")
    print(f"1~10000中共有 {np.sum(new_times <= 2)} 个数对应f的大于两个输入\n")
    

######################################### 3. 前max_num个数中代数素数密度 #####################################################
def prime_Density(density_figure_file_name):
    """
    前max_num个数中代数素数密度
    参数：
    density_figure_file_name：素数密度折线图作为 .png 文件的存储位置位置（参数中无需包含文件后缀）
    """
    print("3. 前max_num个数中代数素数密度...")
    density_figure_file_name += density_figure_file_suffix
    
    # 加载数据文件
    with load_isTimes() as loaded_data:
        vectors = {key: loaded_data[key] for key in loaded_data.files}

    # 预计算索引
    numbers = np.arange(1, max_num + 1, dtype=np.int32)

    densitys = {}
    for key, arr in vectors.items():
        cumulative = np.cumsum(arr)
        density_key = key.replace('_time', '_density')
        densitys[density_key] = cumulative / numbers

    # 绘制素数比例变化图
    plt.figure(figsize=(10, 6))
    # plt.plot(range(1, max_num+1), prime_density, 'b-', linewidth=1.5)
    prime_density = prime.load_prime_density()
    plt.plot(numbers, prime_density, linewidth=1.5, label="prime_density")
    for key, density in densitys.items():
        plt.plot(numbers, density, linewidth=1.5, label=key.replace('_density', ''))
    plt.xlabel('numbers')
    plt.ylabel('density')
    plt.title('Density of prime numbers among the first n numbers')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.savefig(density_figure_file_name, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # 打印特定点的值
    two_density = densitys['two_density']
    print("特定b值的素数比例:")
    print(f"b=10: {two_density[9]:.4f}")
    print(f"b=100: {two_density[99]:.4f}")
    print(f"b=1000: {two_density[999]:.4f}")
    print(f"b=10000: {two_density[9999]:.4f}\n")
    

######################################### 4. 前max_num个数中代数素数个数与素数个数差值 #####################################################
def prime_Deviation(deviation_figure_file_name):
    """
    前max_num个数中代数素数个数与素数个数差值
    参数：
    deviation_figure_file_name：差值折线图作为 .png 文件的存储位置位置（参数中无需包含文件后缀）
    """
    print("4. 前max_num个数中代数素数个数与素数个数差值...")
    deviation_figure_file_name += deviation_figure_file_suffix

    # 加载数据文件
    with load_isTimes() as loaded_data:
        vectors = {key: loaded_data[key] for key in loaded_data.files}

    # 预计算索引
    numbers = np.arange(1, max_num + 1, dtype=np.int32)

    deviations = {}
    is_prime = prime.load_is_prime()
    for key, arr in vectors.items():
        deviation = np.cumsum(arr) - np.cumsum(is_prime)
        deviation_key = key.replace('_time', '_deviation')
        deviations[deviation_key] = deviation
    
    # 绘制素数个数差变化图
    plt.figure(figsize=(10, 6))
    # plt.plot(range(1, max_num+1), prime_density, 'b-', linewidth=1.5)
    plt.plot(numbers, np.zeros(numbers.size), linewidth=1.5, label="y = 0")
    for key, deviation in deviations.items():
        plt.plot(numbers, deviation, linewidth=1.5, label=key.replace('_deviation', ''))
    plt.xlabel('numbers')
    plt.ylabel('deviation')
    plt.title('Deviation of (number of new primes) to (number of primes) among the first x numbers')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.savefig(deviation_figure_file_name, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()

    
######################################### 5. 代数素数密度与素数密度（或个数）的比值 #####################################################
def density_Ratio(ratio_figure_file_name):
    """
    代数素数密度与素数密度（或个数）的比值
    参数：
    ratio_figure_file_name：比值折线图作为 .png 文件的存储位置位置（参数中无需包含文件后缀）
    """
    print("5. 代数素数密度与素数密度（或个数）的比值...")
    ratio_figure_file_name += ratio_figure_file_suffix

    # 加载数据文件
    with load_isTimes() as loaded_data:
        vectors = {key: loaded_data[key] for key in loaded_data.files}

    # 预计算索引
    numbers = np.arange(1, max_num + 1, dtype=np.int32)

    ratios = {}
    is_prime = prime.load_is_prime()
    for key, arr in vectors.items():
        ratio = np.cumsum(arr) / np.cumsum(is_prime)
        ratio_key = key.replace('_time', '_ratio')
        ratios[ratio_key] = ratio
    
    # 绘制素数个数差变化图
    plt.figure(figsize=(10, 6))
    # plt.plot(range(1, max_num+1), prime_density, 'b-', linewidth=1.5)
    plt.plot(numbers, np.ones(numbers.size), linewidth=1.5, label="y = 1")
    for key, ratio in ratios.items():
        plt.plot(numbers, ratio, linewidth=1.5, label=key.replace('_ratio', ''))
    plt.xlabel('numbers')
    plt.ylabel('ratio')
    plt.title('Ratio of (density of new primes) to (density of primes) among the first x numbers')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.savefig(ratio_figure_file_name, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()


######################################### end. 生成max_num以内的的全部代数素数 #####################################################
def all_Primes(times = 2, equal_or_less = True):
    """
    生成max_num以内的的全部代数素数
    参数：
    times：把有几种输入（即在输出矩阵中出现的次数）的数看做代数素数
    equal_or_less：把出现次数 = times 还是 <= times 的数看做代数素数
    """
    print("end. 生成max_num以内的的全部代数素数...")

    appear_times = load_appearTime()
    if equal_or_less:
        results = np.where(appear_times == times)[0] + 1  # 索引转回实际数字
    else:
        results = np.where(appear_times <= times)[0] + 1  # 索引转回实际数字
    
    # 显示前20个、后20个代数素数、代数素数个数
    print("前20个代数素数:")
    print(' '.join(f'{p:5d}' for p in results[:20]))
    print()
    
    print("最后20个代数素数:")
    print(' '.join(f'{p:5d}' for p in results[-20:]))
    print()
    
    print(f"代数素数总数: {len(results)}\n")

    
    
######################################### 工具函数 #####################################################
def load_f_matrix(function_index = now_function_index):
    # 加载数据文件
    path = os.path.join(dirs.f_matrixes_folder, f'f_{function_index}_matrix')
    path += f_matrix_file_suffix
    if not os.path.exists(path):
        # 输出错误信息到stderr并退出
        sys.stderr.write(f"错误: 文件 '{path}' 不存在，请先运行 f_Matrix()\n")
        sys.exit(1)  # 非0退出码表示错误
    return np.load(path)

def save_f_matrix(f_matrix, function_index = now_function_index):
    path = os.path.join(dirs.f_matrixes_folder, f'f_{function_index}_matrix')
    path += f_matrix_file_suffix
    np.save(path, f_matrix)

def load_appearTime(function_index = now_function_index):
    # 加载数据文件
    path = os.path.join(dirs.appearTime_vectors_folder, f'appearTime_{function_index}_vector')
    path += appearTime_vector_file_suffix
    if not os.path.exists(path):
        # 输出错误信息到stderr并退出
        sys.stderr.write(f"错误: 文件 '{path}' 不存在，请先运行 appear_Time()\n")
        sys.exit(1)  # 非0退出码表示错误
    return np.load(path)

def save_appearTime(appear_time_vector, function_index = now_function_index):
    path = os.path.join(dirs.appearTime_vectors_folder, f'appearTime_{function_index}_vector')
    path += appearTime_vector_file_suffix
    np.save(path, appear_time_vector)

def load_isTimes(function_index = now_function_index):
    # 加载数据文件
    path = os.path.join(dirs.isTimes_vectors_folder, f'isTimes_{function_index}_vectors')
    path += isTimes_vectors_file_suffix
    if not os.path.exists(path):
        # 输出错误信息到stderr并退出
        sys.stderr.write(f"错误: 文件 '{path}' 不存在，请先运行 appear_Time()\n")
        sys.exit(1)  # 非0退出码表示错误
    return np.load(path)

def save_isTimes(is_times_vectors_dict, function_index = now_function_index):
    path = os.path.join(dirs.isTimes_vectors_folder, f'isTimes_{function_index}_vectors')
    path += isTimes_vectors_file_suffix
    np.savez(path, **is_times_vectors_dict)

def load_prime_density(times = 2, equal_or_less = True):
    if equal_or_less:
        return np.cumsum(load_appearTime() == times) / np.arange(1, max_num + 1, dtype=np.int32)
    return np.cumsum(load_appearTime() <= times) / np.arange(1, max_num + 1, dtype=np.int32)


######################################### 封装 #####################################################
dispathcer = FunctionDispatcher()

@dispathcer.register(description="输出矩阵")
def Matrix():
    f_Matrix()

@dispathcer.register(description="作为结果出现的次数 / 对应的输入种数")
def Times():
    appear_Times(os.path.join(dirs.scatters_folder, f"function_{now_function_index}_times"))

@dispathcer.register(description="代数素数密度")
def Density():
    prime_Density(os.path.join(dirs.density_figures_folder, f"function_{now_function_index}_densitys"))

@dispathcer.register(description="代数素数个数 - 素数个数")
def Deviation():
    prime_Deviation(os.path.join(dirs.deviation_figures_folder, f"function_{now_function_index}_deviations"))

@dispathcer.register(description="代数素数密度 / 素数密度")
def Ratio():
    density_Ratio(os.path.join(dirs.ratio_figures_folder, f"function_{now_function_index}_ratios"))

@dispathcer.register(description="显示前20个、后20个代数素数、代数素数个数")
def Primes(times = 2, equal_or_less = True):
    all_Primes(times, equal_or_less)


######################################### main函数 #####################################################
def main():
    global now_function_index
    global f
    parser = argparse.ArgumentParser(description='代数素数的数据处理工具',)

    # 可选参数
    parser.add_argument('--function', '-f', nargs='*', type=int, default=[0], 
                        choices=range(len(new_functions.functions_map)),
                        help='选择模拟乘法的函数，可多选，默认为第0个')
    parser.add_argument('--all', '-a', action='store_true', 
                        help='执行全部操作')
    parser.add_argument('--matrix', '-m', action='store_true', 
                        help='生成输出矩阵')
    parser.add_argument('--times', '-t', action='store_true', 
                        help='计算每个数在结果矩阵中出现的次数')
    parser.add_argument('--density', '-d', action='store_true', 
                        help='前max_num个数中代数素数密度')
    parser.add_argument('--deviation', '-g', action='store_true', 
                        help='前max_num个数中代数素数个数与素数个数差值')
    parser.add_argument('--ratio', '-r', action='store_true', 
                        help='代数素数密度与素数密度（或个数）的比值')
    parser.add_argument('--show', '-s', action='store_true', 
                        help='显示前20个、后20个代数素数、代数素数个数')
    parser.add_argument('--primes', '-p', nargs='*', type=str, default=[],
                        help='生成全部代数素数，可输入对应的函数输入种数（即在输出矩阵中出现的次数），也可设置种数=特定值（True）还是<=特定值（False）')

    # 解析参数
    args = parser.parse_args()

    times_prime = 2
    equal_or_less = True
    if args.primes:
        if len(args.primes) > 0:
            # 尝试转换为整数
            times_prime = int(args.primes[0])
        if len(args.primes) > 1:
             # 尝试处理布尔值
            if args.primes[1].lower() in ('true', 'yes', '1'):
                equal_or_less = True
            elif args.primes[1].lower() in ('false', 'no', '0'):
                equal_or_less = False

    for f_index in args.function:
        now_function_index = f_index
        f = list(functions_map.values())[now_function_index]
        if args.all:
            dispathcer.run_all(times_prime, equal_or_less)
        else:
            if args.matrix:
                Matrix()
            if args.times:
                Times()
            if args.density:
                Density()
            if args.deviation:
                Deviation()
            if args.ratio:
                Ratio()
            if args.show:
                Primes(times_prime, equal_or_less)


######################################### __main__ #####################################################
if __name__ == "__main__":
    for name, dir in vars(dirs).items():
        if not os.path.exists(dir):
            os.makedirs(dir, exist_ok=True)
    main()

    # f_name = list(functions_map.keys())[now_function_index]
    # f = functions_map[f_name]

    # f_Matrix()
    # appear_Times(os.path.join(dirs.scatters_folder, f"function_{now_function_index}_times"))
    # prime_Density(os.path.join(dirs.density_figures_folder, f"function_{now_function_index}_densitys"))
    # prime_Deviation(os.path.join(dirs.deviation_figures_folder, f"function_{now_function_index}_deviations"))
    # density_Ratio(os.path.join(dirs.ratio_figures_folder, f"function_{now_function_index}_ratios"))
    # all_Primes()