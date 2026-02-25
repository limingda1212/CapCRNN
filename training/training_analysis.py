import re
import matplotlib.pyplot as plt
from matplotlib import rcParams
import numpy as np
from datetime import datetime

# 设置中文字体和图表样式
rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False
plt.style.use('seaborn-v0_8-darkgrid')

def parse_training_log_from_file(log_file):
    """从日志文件中提取训练数据"""
    with open(log_file, 'r', encoding='utf-8') as f:
        log_text = f.read()
    
    lines = log_text.strip().split('\n')
    
    epochs = []
    step_losses = []
    epoch_losses = []
    strict_accuracies = []
    relaxed_accuracies = []
    digit_accuracies = []
    learning_rates = []
    
    current_epoch = None
    
    for line in lines:
        # 提取epoch和step信息
        epoch_match = re.search(r'Epoch \[(\d+)/\d+\] Step \[.*?\] Loss: ([\d.]+) Avg: ([\d.]+)', line)
        if epoch_match:
            epoch_num = int(epoch_match.group(1))
            loss = float(epoch_match.group(2))
            avg_loss = float(epoch_match.group(3))
            
            current_epoch = epoch_num
            step_losses.append({
                'epoch': epoch_num,
                'loss': loss,
                'avg_loss': avg_loss
            })
            continue
        
        # 提取平均损失
        avg_loss_match = re.search(r'平均损失: ([\d.]+)', line)
        if avg_loss_match and current_epoch is not None:
            epoch_loss = float(avg_loss_match.group(1))
            epoch_losses.append({
                'epoch': current_epoch,
                'loss': epoch_loss
            })
            continue
        
        # 提取准确率
        strict_match = re.search(r'严格准确率: ([\d.]+)%', line)
        relaxed_match = re.search(r'放宽准确率: ([\d.]+)%', line)
        digit_match = re.search(r'位数正确率: ([\d.]+)%', line)
        
        if strict_match:
            strict_accuracies.append({
                'epoch': current_epoch,
                'accuracy': float(strict_match.group(1))
            })
        
        if relaxed_match:
            relaxed_accuracies.append({
                'epoch': current_epoch,
                'accuracy': float(relaxed_match.group(1))
            })
        
        if digit_match:
            digit_accuracies.append({
                'epoch': current_epoch,
                'accuracy': float(digit_match.group(1))
            })
        
        # 提取学习率
        lr_match = re.search(r'当前学习率: ([\d.]+)', line)
        if lr_match:
            learning_rates.append({
                'epoch': current_epoch,
                'lr': float(lr_match.group(1))
            })
    
    return {
        'step_losses': step_losses,
        'epoch_losses': epoch_losses,
        'strict_accuracies': strict_accuracies,
        'relaxed_accuracies': relaxed_accuracies,
        'digit_accuracies': digit_accuracies,
        'learning_rates': learning_rates
    }

def create_training_visualization(data, output_file=None):
    """创建训练过程可视化图表"""
    fig, axes = plt.subplots(2, 3, figsize=(20, 14))
    fig.suptitle('CRNN Training Process Analysis', fontsize=18, fontweight='bold')
    
    # 1. 训练损失变化曲线
    ax1 = axes[0, 0]
    if data['step_losses']:
        step_nums = list(range(len(data['step_losses'])))
        losses = [d['loss'] for d in data['step_losses']]
        avg_losses = [d['avg_loss'] for d in data['step_losses']]
        epoch_nums = [d['epoch'] for d in data['step_losses']]
        
        # 绘制损失曲线
        ax1.plot(step_nums, losses, 'b-', alpha=0.3, linewidth=0.5, label='Step Loss')
        ax1.plot(step_nums, avg_losses, 'r-', linewidth=1.5, label='Moving Avg Loss')
        
        # 标记每个epoch的边界
        epoch_changes = []
        for i in range(1, len(epoch_nums)):
            if epoch_nums[i] != epoch_nums[i-1]:
                epoch_changes.append(i)
        
        for change in epoch_changes:
            ax1.axvline(x=change, color='gray', linestyle='--', alpha=0.3, linewidth=0.5)
        
        ax1.set_xlabel('Training Steps', fontsize=12)
        ax1.set_ylabel('Loss Value', fontsize=12)
        ax1.set_title('Training Loss Curve', fontsize=14, fontweight='bold')
        ax1.legend(fontsize=10)
        ax1.grid(True, alpha=0.3)
        
        # 添加统计信息
        max_epoch = max(epoch_nums) if epoch_nums else 0
        ax1.text(0.02, 0.98, f'Total Steps: {len(step_nums)}\nTotal Epochs: {max_epoch}',
                transform=ax1.transAxes, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                fontsize=10)
    
    # 2. 准确率变化趋势
    ax2 = axes[0, 1]
    
    # 创建准确率数据字典
    acc_data = {}
    if data['strict_accuracies']:
        acc_data['Strict Accuracy'] = {
            'epochs': [d['epoch'] for d in data['strict_accuracies']],
            'values': [d['accuracy'] for d in data['strict_accuracies']],
            'color': 'blue',
            'marker': 'o'
        }
    
    if data['relaxed_accuracies']:
        acc_data['Relaxed Accuracy'] = {
            'epochs': [d['epoch'] for d in data['relaxed_accuracies']],
            'values': [d['accuracy'] for d in data['relaxed_accuracies']],
            'color': 'green',
            'marker': 's'
        }
    
    if data['digit_accuracies']:
        acc_data['Digit Accuracy'] = {
            'epochs': [d['epoch'] for d in data['digit_accuracies']],
            'values': [d['accuracy'] for d in data['digit_accuracies']],
            'color': 'red',
            'marker': '^',
            'alpha': 0.7
        }
    
    # 绘制准确率曲线
    for name, acc_info in acc_data.items():
        ax2.plot(acc_info['epochs'], acc_info['values'], 
            color=acc_info['color'],  # 单独指定颜色
            linestyle='-',            # 单独指定线型
            marker=acc_info.get('marker', 'o'),
            markersize=5,
            label=name,
            alpha=acc_info.get('alpha', 1.0))
    
    ax2.set_xlabel('Epoch', fontsize=12)
    ax2.set_ylabel('Accuracy (%)', fontsize=12)
    ax2.set_title('Validation Accuracy Trend', fontsize=14, fontweight='bold')
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    # 自动设置Y轴范围
    all_acc_values = []
    for acc_info in acc_data.values():
        all_acc_values.extend(acc_info['values'])
    
    if all_acc_values:
        min_acc = min(all_acc_values)
        max_acc = max(all_acc_values)
        ax2.set_ylim(max(0, min_acc - 5), min(100, max_acc + 5))
        
        # 标记最佳放宽准确率
        if 'Relaxed Accuracy' in acc_data:
            best_idx = max(range(len(acc_data['Relaxed Accuracy']['values'])), 
                          key=lambda i: acc_data['Relaxed Accuracy']['values'][i])
            best_epoch = acc_data['Relaxed Accuracy']['epochs'][best_idx]
            best_acc = acc_data['Relaxed Accuracy']['values'][best_idx]
            
            ax2.plot(best_epoch, best_acc, 'g*', markersize=15, 
                    markeredgewidth=2, markeredgecolor='black', zorder=5)
            
            ax2.annotate(f'Best: {best_acc:.2f}%', 
                        xy=(best_epoch, best_acc),
                        xytext=(10, 10),
                        textcoords='offset points',
                        fontsize=11,
                        fontweight='bold',
                        color='green',
                        bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.3))
    
    # 3. Epoch平均损失
    ax3 = axes[0, 2]
    if data['epoch_losses']:
        epoch_nums = [d['epoch'] for d in data['epoch_losses']]
        epoch_loss_values = [d['loss'] for d in data['epoch_losses']]
        
        ax3.plot(epoch_nums, epoch_loss_values, 
        color='purple', linestyle='-',  # 分开指定颜色和线型
        marker='D', markersize=6, linewidth=2, alpha=0.8)
        
        # 标记关键点
        for i, (epoch, loss) in enumerate(zip(epoch_nums, epoch_loss_values)):
            if i % 3 == 0 or i == len(epoch_nums) - 1:  # 每3个epoch标记一次
                ax3.text(epoch, loss, f'{loss:.3f}', 
                        fontsize=9, ha='center', va='bottom')
        
        ax3.set_xlabel('Epoch', fontsize=12)
        ax3.set_ylabel('Average Loss', fontsize=12)
        ax3.set_title('Epoch Average Loss', fontsize=14, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        
        # 添加趋势线
        if len(epoch_nums) > 1:
            z = np.polyfit(epoch_nums, epoch_loss_values, 1)
            p = np.poly1d(z)
            ax3.plot(epoch_nums, p(epoch_nums), 
                color='red', linestyle='--', alpha=0.5, linewidth=1, 
                label=f'Trend Line: y={z[0]:.3f}x+{z[1]:.3f}')
            ax3.legend(fontsize=9)
    
    # 4. 学习率衰减过程
    ax4 = axes[1, 0]
    if data['learning_rates']:
        lr_epochs = [d['epoch'] for d in data['learning_rates']]
        lr_values = [d['lr'] for d in data['learning_rates']]
        
        ax4.plot(lr_epochs, lr_values, 
        color='orange', linestyle='-',  # 分开指定颜色和线型
        marker='v', markersize=6, linewidth=2, alpha=0.8)
        
        # 使用对数坐标
        ax4.set_yscale('log')
        
        # 标记学习率下降点
        lr_drops = []
        for i in range(1, len(lr_values)):
            if lr_values[i] < lr_values[i-1] * 0.95:  # 下降超过5%
                lr_drops.append((lr_epochs[i], lr_values[i]))
        
        for epoch, lr in lr_drops:
            ax4.plot(epoch, lr, '*', color='red', markersize=10)
            ax4.text(epoch, lr*1.5, f'Drop\n{lr:.2e}', 
                    fontsize=9, ha='center', va='bottom', color='red')
        
        ax4.set_xlabel('Epoch', fontsize=12)
        ax4.set_ylabel('Learning Rate (log scale)', fontsize=12)
        ax4.set_title('Learning Rate Decay Process', fontsize=14, fontweight='bold')
        ax4.grid(True, alpha=0.3, which='both')
        
        # 添加学习率范围信息
        if lr_values:
            ax4.text(0.02, 0.98, f'Initial LR: {lr_values[0]:.2e}\nCurrent LR: {lr_values[-1]:.2e}',
                    transform=ax4.transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5),
                    fontsize=10)
    
    # 5. 损失分布直方图
    ax5 = axes[1, 1]
    if data['step_losses']:
        losses = [d['loss'] for d in data['step_losses']]
        
        # 过滤异常大值
        losses_filtered = [l for l in losses if l < 10]  # 过滤掉大于10的异常损失
        
        ax5.hist(losses_filtered, bins=50, color='skyblue', edgecolor='black', alpha=0.7)
        ax5.set_xlabel('Loss Value', fontsize=12)
        ax5.set_ylabel('频数', fontsize=12)
        ax5.set_title('Loss Distribution Histogram', fontsize=14, fontweight='bold')
        ax5.grid(True, alpha=0.3)
        
        # 添加统计信息
        if losses_filtered:
            mean_loss = np.mean(losses_filtered)
            median_loss = np.median(losses_filtered)
            std_loss = np.std(losses_filtered)
            
            ax5.axvline(mean_loss, color='red', linestyle='--', linewidth=2, 
                       label=f'Mean: {mean_loss:.3f}')
            ax5.axvline(median_loss, color='green', linestyle='--', linewidth=2,
                       label=f'Median: {median_loss:.3f}')
            
            ax5.text(0.02, 0.98, 
                    f'Samples: {len(losses_filtered)}\nMean: {mean_loss:.3f}\nStd Dev: {std_loss:.3f}',
                    transform=ax5.transAxes, verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                    fontsize=10)
            
            ax5.legend(fontsize=9)
    
        # 6. 训练进度和性能总结
    ax6 = axes[1, 2]
    ax6.axis('off')  # 关闭坐标轴
    
    # 创建总结文本
    summary_text = "Training Summary\n\n"
    
    # 基本统计
    if data['step_losses']:
        total_steps = len(data['step_losses'])
        epochs_set = set([d['epoch'] for d in data['step_losses']])
        total_epochs = len(epochs_set)
        summary_text += f"Total Training Steps: {total_steps}\n"
        summary_text += f"Completed Epochs: {total_epochs}\n\n"
    
    # 损失统计
    if data['epoch_losses']:
        first_loss = data['epoch_losses'][0]['loss']
        last_loss = data['epoch_losses'][-1]['loss']
        loss_reduction = ((first_loss - last_loss) / first_loss) * 100
        summary_text += f"Initial Loss: {first_loss:.4f}\n"
        summary_text += f"Final Loss: {last_loss:.4f}\n"
        summary_text += f"Loss Reduction: {loss_reduction:.1f}%\n\n"
    
    # 准确率统计
    if data['relaxed_accuracies']:
        best_acc = max(data['relaxed_accuracies'], key=lambda x: x['accuracy'])
        last_acc = data['relaxed_accuracies'][-1]['accuracy']
        summary_text += f"Best Accuracy: {best_acc['accuracy']:.2f}%\n"
        summary_text += f"    (Epoch {best_acc['epoch']})\n"
        summary_text += f"Final Accuracy: {last_acc:.2f}%\n\n"
    
    if data['strict_accuracies']:
        best_strict = max(data['strict_accuracies'], key=lambda x: x['accuracy'])
        summary_text += f"Best Strict Accuracy: {best_strict['accuracy']:.2f}%\n\n"
    
    # 学习率统计
    if data['learning_rates']:
        initial_lr = data['learning_rates'][0]['lr']
        current_lr = data['learning_rates'][-1]['lr']
        lr_reduction = ((initial_lr - current_lr) / initial_lr) * 100
        summary_text += f"Initial Learning Rate: {initial_lr:.6f}\n"
        summary_text += f"Current Learning Rate: {current_lr:.6f}\n"
        summary_text += f"Learning Rate Reduction: {lr_reduction:.1f}%"
    
    # 显示总结文本
    ax6.text(0.1, 0.5, summary_text, fontsize=12, 
            verticalalignment='center', fontfamily='monospace')
    
    plt.tight_layout()
    
    # 保存图表
    if output_file:
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"图表已保存为: {output_file}")
    
    plt.show()
    
    return fig

def print_detailed_statistics(data):
    """打印详细统计信息"""
    print("=" * 70)
    print("训练过程详细统计")
    print("=" * 70)
    
    if data['epoch_losses']:
        print("\n1. 损失统计:")
        print("-" * 30)
        losses = [d['loss'] for d in data['epoch_losses']]
        epochs = [d['epoch'] for d in data['epoch_losses']]
        
        print(f"   平均损失范围: {min(losses):.4f} - {max(losses):.4f}")
        print(f"   最终损失: {losses[-1]:.4f}")
        
        # 找到损失最低的epoch
        min_loss_idx = losses.index(min(losses))
        print(f"   最低损失: {losses[min_loss_idx]:.4f} (Epoch {epochs[min_loss_idx]})")
    
    if data['relaxed_accuracies']:
        print("\n2. 准确率统计:")
        print("-" * 30)
        accuracies = [d['accuracy'] for d in data['relaxed_accuracies']]
        acc_epochs = [d['epoch'] for d in data['relaxed_accuracies']]
        
        print(f"   放宽准确率范围: {min(accuracies):.2f}% - {max(accuracies):.2f}%")
        print(f"   最终放宽准确率: {accuracies[-1]:.2f}%")
        
        # 找到准确率最高的epoch
        max_acc_idx = accuracies.index(max(accuracies))
        print(f"   最高放宽准确率: {accuracies[max_acc_idx]:.2f}% (Epoch {acc_epochs[max_acc_idx]})")
        
        # 计算准确率提升
        if len(accuracies) > 1:
            acc_improvement = accuracies[-1] - accuracies[0]
            print(f"   准确率提升: {acc_improvement:.2f}%")
    
    if data['strict_accuracies']:
        strict_acc = [d['accuracy'] for d in data['strict_accuracies']]
        print(f"   严格准确率范围: {min(strict_acc):.2f}% - {max(strict_acc):.2f}%")
        print(f"   最终严格准确率: {strict_acc[-1]:.2f}%")
    
    if data['digit_accuracies']:
        digit_acc = [d['accuracy'] for d in data['digit_accuracies']]
        print(f"   位数准确率范围: {min(digit_acc):.2f}% - {max(digit_acc):.2f}%")
        print(f"   最终位数准确率: {digit_acc[-1]:.2f}%")
    
    if data['learning_rates']:
        print("\n3. 学习率统计:")
        print("-" * 30)
        lrs = [d['lr'] for d in data['learning_rates']]
        lr_epochs = [d['epoch'] for d in data['learning_rates']]
        
        print(f"   学习率范围: {min(lrs):.6f} - {max(lrs):.6f}")
        print(f"   最终学习率: {lrs[-1]:.6f}")
        
        # 统计学习率下降次数
        lr_drops = 0
        for i in range(1, len(lrs)):
            if lrs[i] < lrs[i-1]:
                lr_drops += 1
        
        print(f"   学习率下降次数: {lr_drops}")
    
    print("\n4. 训练进度:")
    print("-" * 30)
    if data['step_losses']:
        steps_per_epoch = {}
        for step in data['step_losses']:
            epoch = step['epoch']
            steps_per_epoch[epoch] = steps_per_epoch.get(epoch, 0) + 1
        
        print(f"   总训练步数: {len(data['step_losses'])}")
        print(f"   已训练Epoch数: {len(steps_per_epoch)}")
        
        if steps_per_epoch:
            avg_steps = sum(steps_per_epoch.values()) / len(steps_per_epoch)
            print(f"   平均每Epoch步数: {avg_steps:.0f}")
    
    print("=" * 70)

# 主程序
if __name__ == "__main__":
    # 从日志文件解析数据
    log_file = "log.txt"  # 修改为你的日志文件路径
    print("正在解析训练日志...")
    
    try:
        data = parse_training_log_from_file(log_file)
        print("日志解析完成!")
        
        # 打印详细统计信息
        print_detailed_statistics(data)
        
        # 创建可视化图表
        print("\n正在生成可视化图表...")
        fig = create_training_visualization(data, output_file=f"analysis/training_analysis_{datetime.now()}.png")
        
        print("\n分析完成!")
        
    except FileNotFoundError:
        print(f"错误: 找不到日志文件 '{log_file}'")
        print("请确保日志文件在当前目录下，或修改文件路径。")
    except Exception as e:
        print(f"处理日志时发生错误: {e}")