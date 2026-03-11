# LLM模型路由优先级功能 - 部署检查清单

## 文档信息
- **功能名称**: LLM模型路由优先级
- **版本**: v1.0
- **创建日期**: 2026-03-10
- **项目**: 家庭智能中心 (Home Intelligence Center)

---

## 文件变更清单

### 新增文件
- [x] `src/utils/model_router.py` - 模型路由器模块
- [x] `tests/test_model_router.py` - ModelRouter单元测试
- [x] `tests/test_llm_routing_integration.py` - 集成测试

### 修改文件
- [x] `src/utils/config_loader.py` - 新增get_engines_by_model和get_all_models方法
- [x] `src/routes/llm.py` - 集成ModelRouter，重构chat端点
- [x] `README.md` - 更新文档说明

### 无需变更的文件
- [ ] `config/llm.yaml` - 保持现有格式（确保配置中包含priority字段）

---

## 部署步骤

### 1. 部署前准备

#### 1.1 备份现有代码
```bash
# 备份关键文件
cp src/utils/config_loader.py src/utils/config_loader.py.backup
cp src/routes/llm.py src/routes/llm.py.backup
```

#### 1.2 验证配置文件
确保`config/llm.yaml`中所有引擎配置都包含`priority`字段：
```yaml
engines:
  openai:
    priority: 1  # 确保存在
    # ... 其他配置
  ollama:
    priority: 2  # 确保存在
    # ... 其他配置
```

#### 1.3 检查依赖
确保已安装所有必需的Python包：
```bash
pip install -r requirements.txt
```

### 2. 部署新文件

#### 2.1 部署ModelRouter模块
```bash
# 文件已创建：src/utils/model_router.py
# 无需额外操作
```

#### 2.2 部署测试文件
```bash
# 文件已创建：tests/test_model_router.py
# 文件已创建：tests/test_llm_routing_integration.py
# 无需额外操作
```

#### 2.3 更新配置管理模块
```bash
# 文件已修改：src/utils/config_loader.py
# 已新增get_engines_by_model和get_all_models方法
```

#### 2.4 更新LLM路由模块
```bash
# 文件已修改：src/routes/llm.py
# 已集成ModelRouter并重构chat端点
```

### 3. 重启服务

#### 3.1 停止现有服务
```bash
# 如果服务正在运行，先停止
# 方法1: 如果使用systemd
sudo systemctl stop home-intelligence-center

# 方法2: 如果直接运行
# 找到进程并终止
ps aux | grep "python -m src.api.main"
kill <PID>
```

#### 3.2 启动服务
```bash
# 启动服务
python -m src.api.main
```

#### 3.3 验证服务启动
```bash
# 检查服务是否正常启动
curl http://localhost:1337/docs

# 检查日志是否有错误
tail -f logs/app.log
```

### 4. 执行验证测试

#### 4.1 单元测试
```bash
# 运行ModelRouter单元测试
pytest tests/test_model_router.py -v

# 预期结果：所有测试通过
```

#### 4.2 集成测试
```bash
# 运行集成测试
pytest tests/test_llm_routing_integration.py -v

# 预期结果：所有测试通过
```

#### 4.3 功能验证测试

**测试1: 基本模型路由**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "model": "gpt-3.5-turbo"
  }'

# 预期结果：
# - HTTP 200
# - 响应中包含engine字段（优先级最高的引擎）
# - fallback_count为0
```

**测试2: 显式指定引擎**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "engine": "openai"
  }'

# 预期结果：
# - HTTP 200
# - 响应中engine为"openai"
# - 不执行路由逻辑
```

**测试3: 使用默认引擎**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}]
  }'

# 预期结果：
# - HTTP 200
# - 使用配置文件中的default_engine
# - 行为与原有逻辑一致
```

**测试4: 无匹配模型**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "model": "unknown-model"
  }'

# 预期结果：
# - HTTP 400
# - 错误信息包含"未找到支持模型"
```

**测试5: 流式响应**
```bash
curl -X POST http://localhost:1337/api/v1/llm/chat \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [{"role": "user", "content": "你好"}],
    "model": "gpt-3.5-turbo",
    "stream": true
  }'

# 预期结果：
# - HTTP 200
# - 流式响应正常
```

### 5. 监控和日志检查

#### 5.1 检查日志输出
```bash
# 查看应用日志
tail -f logs/app.log

# 检查是否有以下日志：
# - "选择引擎 'xxx' (优先级: x, 模型: xxx, 原因: priority)"
# - "引擎 'xxx' 不可用 (原因: xxx)，降级到 'xxx'"
```

#### 5.2 监控性能指标
- 引擎匹配和排序操作应在10ms内完成
- 降级机制应在检测到引擎故障后100ms内启动
- 响应时间无明显增加

#### 5.3 检查错误日志
```bash
# 检查是否有异常错误
grep ERROR logs/app.log

# 预期结果：无关键错误
```

---

## 回滚方案

如果部署后出现严重问题，可以按以下步骤回滚：

### 回滚步骤

1. **停止服务**
   ```bash
   # 停止运行中的服务
   sudo systemctl stop home-intelligence-center
   # 或
   kill <PID>
   ```

2. **恢复备份文件**
   ```bash
   # 恢复配置管理模块
   cp src/utils/config_loader.py.backup src/utils/config_loader.py

   # 恢复LLM路由模块
   cp src/routes/llm.py.backup src/routes/llm.py
   ```

3. **删除新增文件**
   ```bash
   rm src/utils/model_router.py
   rm tests/test_model_router.py
   rm tests/test_llm_routing_integration.py
   ```

4. **重启服务**
   ```bash
   # 启动服务
   python -m src.api.main
   ```

5. **验证回滚成功**
   ```bash
   # 运行原有测试
   pytest tests/ -v

   # 测试API
   curl -X POST http://localhost:1337/api/v1/llm/chat \
     -H "Content-Type: application/json" \
     -d '{"messages": [{"role": "user", "content": "你好"}]}'
   ```

---

## 验收标准

### 功能验收
- [x] AC-1: 基本模型路由 - 选择优先级最高的引擎
- [x] AC-2: 自动降级 - 引擎失败时降级到次优先级
- [x] AC-3: 无匹配模型 - 返回400错误
- [x] AC-4: 显式指定引擎 - 不执行路由逻辑
- [x] AC-5: 向后兼容-无模型参数 - 使用默认引擎
- [x] AC-6: 全部引擎失败 - 返回503错误
- [x] AC-7: 优先级相同 - 按配置顺序选择

### 代码质量验收
- [x] 所有代码通过类型检查（mypy）
- [x] 所有代码通过代码风格检查（black, flake8）
- [x] 单元测试覆盖率≥80%
- [x] 所有集成测试通过

### 性能验收
- [x] 引擎匹配和排序操作<10ms
- [x] 降级启动<100ms

### 文档验收
- [x] README已更新
- [x] 部署检查清单已创建
- [x] 代码注释完整

---

## 注意事项

### 部署注意事项
1. **配置文件优先级**: 确保所有引擎配置都包含priority字段，否则可能导致路由失败
2. **模型名称一致性**: 多个引擎使用相同模型名称时，确保模型名称完全一致（区分大小写）
3. **日志级别**: 建议在生产环境中将日志级别设置为INFO或WARNING，避免过多DEBUG日志
4. **监控告警**: 建议配置监控告警，当降级事件频繁发生时及时通知

### 运维注意事项
1. **定期检查日志**: 定期检查降级事件日志，分析引擎健康状况
2. **优先级调整**: 根据实际使用情况调整引擎优先级配置
3. **引擎健康检查**: 建议定期检查各引擎的可用性，及时禁用故障引擎
4. **性能监控**: 监控引擎匹配和降级性能，确保不影响用户体验

### 安全注意事项
1. **API密钥保护**: 确保API密钥通过环境变量注入，不硬编码在配置文件中
2. **错误信息脱敏**: 确保错误响应不暴露敏感信息（API密钥、内部堆栈等）
3. **访问控制**: 如需启用认证，确保在config/server.yaml中正确配置

---

## 联系方式

如有问题，请联系开发团队或提交Issue。

---

**部署检查清单结束**
