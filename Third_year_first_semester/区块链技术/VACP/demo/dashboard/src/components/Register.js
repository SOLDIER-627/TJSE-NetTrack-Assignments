import React, { useState } from 'react';
import './Login.css';
import api from '../api';

function Register({ onRegister, onSwitchToLogin }) {
  const [username, setUsername] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setSuccess(null);

    try {
      const result = await api.register(username);
      if (result.success) {
        setSuccess({
          username: result.username,
          address: result.address,
          privateKey: result.private_key
        });
      }
    } catch (err) {
      setError(err.message || '注册失败');
    } finally {
      setLoading(false);
    }
  };

  const handleCopyPrivateKey = () => {
    if (success?.privateKey) {
      navigator.clipboard.writeText(success.privateKey);
      alert('私钥已复制到剪贴板！请妥善保管。');
    }
  };

  if (success) {
    return (
      <div className="login-container">
        <div className="login-box">
          <h1>✅ 注册成功！</h1>
          <div className="success-info">
            <div className="info-item">
              <strong>用户名：</strong>
              <code>{success.username}</code>
            </div>
            <div className="info-item">
              <strong>地址：</strong>
              <code>{success.address}</code>
            </div>
            <div className="info-item">
              <strong>私钥：</strong>
              <div className="private-key-display">
                <code>{success.privateKey}</code>
                <button onClick={handleCopyPrivateKey} className="copy-button">
                  复制
                </button>
              </div>
            </div>
            <div className="warning-box">
              <strong>⚠️ 重要提示：</strong>
              <ul>
                <li>请立即保存您的私钥！</li>
                <li>私钥丢失后无法找回</li>
                <li>不要将私钥分享给他人</li>
                <li>您可以使用用户名或私钥登录</li>
              </ul>
            </div>
            <button 
              onClick={() => {
                setSuccess(null);
                setUsername('');
                if (onRegister) {
                  onRegister({ username: success.username, address: success.address });
                }
              }} 
              className="login-button"
            >
              立即登录
            </button>
            <button 
              onClick={() => {
                setSuccess(null);
                setUsername('');
                if (onSwitchToLogin) {
                  onSwitchToLogin();
                }
              }} 
              className="login-button secondary"
              style={{ marginTop: '10px' }}
            >
              返回登录
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="login-container">
      <div className="login-box">
        <h1>📝 VACP 注册</h1>
        <p className="subtitle">创建新账户，系统将自动生成私钥</p>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="username">用户名</label>
            <input
              type="text"
              id="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="输入用户名"
              required
              minLength={3}
              maxLength={20}
            />
            <small>3-20个字符，用于登录</small>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" disabled={loading} className="login-button">
            {loading ? '注册中...' : '注册'}
          </button>
        </form>

        <div className="switch-auth">
          <p>已有账户？ <button onClick={onSwitchToLogin} className="link-button">点击登录</button></p>
        </div>
      </div>
    </div>
  );
}

export default Register;

