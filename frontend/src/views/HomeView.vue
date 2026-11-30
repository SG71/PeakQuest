<template>
  <main class="landing">
    <header class="site-header">
      <RouterLink class="brand" to="/" aria-label="Trailhead home">
        <span class="brand-mark">T</span>
        <span>Trailhead</span>
      </RouterLink>
      <nav aria-label="Main navigation">
        <RouterLink class="nav-text-link" to="/login">Log in</RouterLink>
        <RouterLink class="button button-small" to="/signup">Create account <span aria-hidden="true">↗</span></RouterLink>
      </nav>
    </header>

    <section class="hero hero-section">
      <div class="hero-copy">
        <p class="eyebrow"><span class="eyebrow-mark"></span> YOUR NEXT ADVENTURE STARTS HERE</p>
        <h1>Find your trail.<br /><span>Find your people.</span></h1>
        <p class="intro">
          Discover remarkable treks, book your place, and explore the outdoors with a community that shares your spirit.
        </p>
        <div class="hero-actions">
          <RouterLink class="button" to="/signup">Explore adventures <span aria-hidden="true">→</span></RouterLink>
          <RouterLink class="quiet-link" to="/login">I already have an account <span aria-hidden="true">↗</span></RouterLink>
        </div>
        <div class="hero-proof">
          <span class="proof-icon" aria-hidden="true">✓</span>
          <span><strong>Thoughtfully planned journeys</strong><small>From first look to trailhead</small></span>
        </div>
      </div>

      <div class="hero-visual" aria-hidden="true">
        <div class="hero-scene">
          <span class="scene-sun"></span>
          <span class="scene-ridge scene-ridge-back"></span>
          <span class="scene-ridge scene-ridge-front"></span>
          <span class="scene-trail"></span>
          <span class="scene-caption">THE GREAT OUTDOORS<br /><strong>IS CLOSER THAN YOU THINK</strong></span>
        </div>
        <div class="floating-note">
          <span class="floating-note-icon">⌁</span>
          <span><small>YOUR NEXT CHAPTER</small><strong>Starts out there.</strong></span>
          <span class="floating-arrow">↗</span>
        </div>
        <span class="visual-index">01 <i></i> 03</span>
      </div>
    </section>

    <section class="feature-section" aria-labelledby="feature-title">
      <div class="section-heading">
        <div>
          <p class="eyebrow">A BETTER WAY OUT</p>
          <h2 id="feature-title">Make the journey yours.</h2>
        </div>
        <p>Less time planning. More time finding the view that takes your breath away.</p>
      </div>
      <div class="feature-grid">
        <article class="feature-card">
          <span class="feature-number">01</span>
          <span class="feature-icon" aria-hidden="true">⌕</span>
          <h3>Find your next trek</h3>
          <p>Explore handpicked routes by destination, difficulty, and the kind of adventure you’re looking for.</p>
        </article>
        <article class="feature-card">
          <span class="feature-number">02</span>
          <span class="feature-icon" aria-hidden="true">↗</span>
          <h3>Book with confidence</h3>
          <p>See the details, check availability, and keep every reservation together in one simple place.</p>
        </article>
        <article class="feature-card">
          <span class="feature-number">03</span>
          <span class="feature-icon" aria-hidden="true">♧</span>
          <h3>Go further together</h3>
          <p>Meet the people and guides who make a great trail feel like the start of something bigger.</p>
        </article>
      </div>
    </section>

    <section class="closing-banner">
      <div>
        <p class="eyebrow">THE TRAIL IS CALLING</p>
        <h2>Your next great story is waiting.</h2>
      </div>
      <RouterLink class="button button-light" to="/signup">Start exploring <span aria-hidden="true">→</span></RouterLink>
    </section>

    <footer class="site-footer">
      <RouterLink class="brand" to="/"><span class="brand-mark">T</span><span>Trailhead</span></RouterLink>
      <span>Plan a trek. Make a memory.</span>
      <span>Adventure, thoughtfully arranged.</span>
    </footer>
  </main>
</template>
