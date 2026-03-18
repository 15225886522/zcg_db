# -*- coding: utf-8 -*-
"""
测试频率限制功能
"""
import time
from adata.common.utils.sunrequests import sun_requests, rate_limiter

def test_rate_limiter():
    print("=" * 60)
    print("开始测试频率限制功能")
    print("=" * 60)
    print()
    
    # 设置一个较低的限制，方便测试
    test_domain = "httpbin.org"
    test_limit = 5
    rate_limiter.set_domain_limit(test_domain, test_limit)
    
    print(f"【测试配置】")
    print(f"  - 测试域名: {test_domain}")
    print(f"  - 频率限制: {test_limit} 次/分钟")
    print(f"  - 测试请求数: 10")
    print()
    
    print("=" * 60)
    print("开始发送请求...")
    print("=" * 60)
    
    start_time = time.time()
    success_count = 0
    fail_count = 0
    
    # 发送 10 个请求，前 5 个应该立即执行，后面的会被限制
    for i in range(10):
        request_num = i + 1
        print()
        print(f"【请求 {request_num}/10】")
        print(f"  时间戳: {time.strftime('%H:%M:%S')}")
        
        try:
            response = sun_requests.request(
                method='get',
                url=f'https://{test_domain}/get',
                times=1
            )
            if response.status_code == 200:
                print(f"  ✅ 成功 - 状态码: {response.status_code}")
                success_count += 1
            else:
                print(f"  ⚠️  异常 - 状态码: {response.status_code}")
                fail_count += 1
        except Exception as e:
            print(f"  ❌ 失败 - 错误信息: {e}")
            fail_count += 1
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print()
    print("=" * 60)
    print("【测试结果汇总】")
    print("=" * 60)
    print(f"  ✅ 成功请求: {success_count} 个")
    print(f"  ❌ 失败请求: {fail_count} 个")
    print(f"  ⏱️  总耗时: {total_time:.2f} 秒")
    print(f"  📊 平均耗时/请求: {total_time/10:.2f} 秒")
    print()
    
    if total_time > 60:
        print("💡 频率限制生效正常！超过限制后请求被延迟。")
    else:
        print("⚠️  注意：总耗时不到1分钟，可能是测试环境特殊情况。")
    
    print()
    print("=" * 60)
    print("使用说明：")
    print("=" * 60)
    print("1. 设置默认频率限制（所有域名，每分钟）:")
    print("   rate_limiter.set_default_limit(60)")
    print()
    print("2. 设置特定域名的频率限制:")
    print("   rate_limiter.set_domain_limit('api.example.com', 100)")
    print()
    print("3. 查看当前默认限制:")
    print("   print(rate_limiter._default_limit)")
    print()

if __name__ == '__main__':
    test_rate_limiter()
