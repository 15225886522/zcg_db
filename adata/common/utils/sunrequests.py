# -*- coding: utf-8 -*-
"""
代理:https://jahttp.zhimaruanjian.com/getapi/

@desc: adata 请求工具类
@author: 1nchaos
@time:2023/3/30
@log: 封装请求次数，增加频率限制
"""

import threading
import time
from urllib.parse import urlparse

import requests


class SunProxy(object):
    _data = {}
    _instance_lock = threading.Lock()

    def __init__(self):
        pass

    def __new__(cls, *args, **kwargs):
        if not hasattr(SunProxy, "_instance"):
            with SunProxy._instance_lock:
                if not hasattr(SunProxy, "_instance"):
                    SunProxy._instance = object.__new__(cls)

    @classmethod
    def set(cls, key, value):
        cls._data[key] = value

    @classmethod
    def get(cls, key):
        return cls._data.get(key)

    @classmethod
    def delete(cls, key):
        if key in cls._data:
            del cls._data[key]


class RateLimiter(object):
    _instance = None
    _lock = threading.Lock()
    _default_limit = 30
    _domain_limits = {}
    _request_history = {}

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def set_default_limit(cls, limit):
        with cls._lock:
            cls._default_limit = limit

    @classmethod
    def set_domain_limit(cls, domain, limit):
        with cls._lock:
            cls._domain_limits[domain] = limit

    @classmethod
    def _get_limit(cls, domain):
        return cls._domain_limits.get(domain, cls._default_limit)
    
    @classmethod
    def wait_if_needed(cls, url):
        domain = urlparse(url).netloc
        while True:                          # 修改1：用循环代替递归
            now = time.time()
            one_minute_ago = now - 60
            with cls._lock:                  # 每次循环重新获取锁
                # 初始化或清理历史记录
                if domain not in cls._request_history:
                    cls._request_history[domain] = []
                history = cls._request_history[domain]
                history = [t for t in history if t > one_minute_ago]
                cls._request_history[domain] = history

                limit = cls._get_limit(domain)
                if len(history) < limit:      # 有可用配额
                    history.append(now)       # 记录当前请求时间
                    return                    # 退出循环，请求放行

                # 达到限制，计算需要等待的时间
                wait_time = history[0] - one_minute_ago
                if wait_time < 0:
                    wait_time = 0
            # 修改2：在锁外等待，避免阻塞其他线程
            if wait_time > 0:
                time.sleep(wait_time)
            # 等待结束后自动进入下一次循环，重新检查配额
    # @classmethod
    # def wait_if_needed(cls, url):
    #     domain = urlparse(url).netloc
    #     now = time.time()
    #     one_minute_ago = now - 60

    #     with cls._lock:
    #         if domain not in cls._request_history:
    #             cls._request_history[domain] = []

    #         history = cls._request_history[domain]
    #         history = [t for t in history if t > one_minute_ago]
    #         cls._request_history[domain] = history

    #         limit = cls._get_limit(domain)
    #         if len(history) >= limit:
    #             wait_time = history[0] - one_minute_ago
    #             if wait_time > 0:
    #                 time.sleep(wait_time)
    #             cls.wait_if_needed(url)
    #             return

    #         history.append(now)


class SunRequests(object):
    def __init__(self, sun_proxy: SunProxy = None) -> None:
        super().__init__()
        self.sun_proxy = sun_proxy

    def request(self, method='get', url=None, times=3, retry_wait_time=1588, proxies=None, wait_time=None, **kwargs):
        """
        简单封装的请求，参考requests，增加循环次数和次数之间的等待时间
        :param proxies: 代理配置
        :param method: 请求方法： get；post
        :param url: url
        :param times: 次数，int
        :param retry_wait_time: 重试等待时间，毫秒
        :param wait_time: 等待时间：毫秒；表示每个请求的间隔时间，在请求之前等待sleep，主要用于防止请求太频繁的限制。
        :param kwargs: 其它 requests 参数，用法相同
        :return: res
        """
        # 0. 频率限制检查
        RateLimiter.wait_if_needed(url)
        # 1. 获取设置代理
        proxies = self.__get_proxies(proxies)
        # 2. 请求数据结果
        res = None
        for i in range(times):
            if wait_time:
                time.sleep(wait_time / 1000)
            res = requests.request(method=method, url=url, proxies=proxies, **kwargs)
            if res.status_code in (200, 404):
                return res
            time.sleep(retry_wait_time / 1000)
            if i == times - 1:
                return res
        return res

    def __get_proxies(self, proxies):
        """
        获取代理配置
        """
        if proxies is None:
            proxies = {}
        is_proxy = SunProxy.get('is_proxy')
        ip = SunProxy.get('ip')
        proxy_url = SunProxy.get('proxy_url')
        if not ip and is_proxy and proxy_url:
            ip = requests.get(url=proxy_url).text.replace('\r\n', '') \
                .replace('\r', '').replace('\n', '').replace('\t', '')
        if is_proxy and ip:
            proxies = {'https': f"http://{ip}", 'http': f"http://{ip}"}
        return proxies


sun_requests = SunRequests()
rate_limiter = RateLimiter()
