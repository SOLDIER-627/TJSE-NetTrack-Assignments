import React, { useState } from 'react';
import './Login.css';
import api from '../api';

function Login({ onLogin, onSwitchToRegister }) {
  const [usernameOrKey, setUsernameOrKey] = useState('');
  const [loginType, setLoginType] = useState('auto'); // 'auto', 'username', 'private_key'
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const result = await api.login(usernameOrKey, loginType);
      if (result.success) {
        onLogin(result.user);
      }
    } catch (err) {
      setError(err.message || '登录失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <h1>🔐 VACP 登录</h1>
        <p className="subtitle">使用用户名或私钥登录到VACP网络</p>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="usernameOrKey">用户名或私钥</label>
            <input
              type={loginType === 'private_key' ? 'password' : 'text'}
              id="usernameOrKey"
              value={usernameOrKey}
              onChange={(e) => setUsernameOrKey(e.target.value)}
              placeholder={loginType === 'private_key' ? '0x...' : '输入用户名'}
              required
            />
            <small>
              {loginType === 'auto' && '输入用户名或私钥，系统会自动识别'}
              {loginType === 'username' && '输入您的用户名'}
              {loginType === 'private_key' && '输入您的以太坊私钥（用于签名交易）'}
            </small>
          </div>

          <div className="form-group">
            <label>登录方式</label>
            <div className="radio-group">
              <label>
                <input
                  type="radio"
                  value="auto"
                  checked={loginType === 'auto'}
                  onChange={(e) => setLoginType(e.target.value)}
                />
                自动识别
              </label>
              <label>
                <input
                  type="radio"
                  value="username"
                  checked={loginType === 'username'}
                  onChange={(e) => setLoginType(e.target.value)}
                />
                用户名
              </label>
              <label>
                <input
                  type="radio"
                  value="private_key"
                  checked={loginType === 'private_key'}
                  onChange={(e) => setLoginType(e.target.value)}
                />
                私钥
              </label>
            </div>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" disabled={loading} className="login-button">
            {loading ? '登录中...' : '登录'}
          </button>
        </form>

        <div className="switch-auth">
          <p>没有账户？ <button onClick={onSwitchToRegister} className="link-button">点击注册</button></p>
        </div>
      </div>
    </div>
  );
}

export default Login;

