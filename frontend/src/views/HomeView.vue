
<template>
  <div class="home">
    <nav class="navbar">
      <h2>FreelanceHub</h2>

      <div class="nav-links">
        <router-link to="/login">Login</router-link>
        <router-link to="/register" class="register-btn">
          Get Started
        </router-link>
      </div>
    </nav>

    <main class="hero">
      <p class="tagline">YOUR WORK. YOUR FUTURE.</p>

      <h1>
        Find Work.<br />
        Build Your <span>Future.</span>
      </h1>

      <p class="description">
        Connect talented freelancers with clients.
        Discover opportunities, showcase your skills,
        and grow your career with FreelanceHub.
      </p>

      <div class="hero-buttons">
        <router-link to="/register" class="primary-btn">
          Get Started
        </router-link>

        <router-link to="/login" class="secondary-btn">
          Sign In
        </router-link>
      </div>
    </main>
  </div>
</template>
