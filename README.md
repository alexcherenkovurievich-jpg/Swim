import React from 'react';

const PortfolioSite = () => {
  const colors = {
    dark: '#291C0E',
    brown: '#6E473B',
    taupe: '#A78D78',
    beige: '#BEB5A9',
    light: '#E1D4C2',
  };

  const services = [
    'Свадьбы', 'Юбилеи', 'Корпоративы', 
    'Выпускные', 'Официальные мероприятия', 'Спортивные праздники'
  ];

  const wowEffects = [
    'Пародии на звезд эстрады', 'Ростовые куклы', 'Профессиональный живой вокал',
    'Тяжелый дым и конфетти', 'Звуковое и световое оборудование', 'Караоке'
  ];

  return (
    <div style={{ 
      backgroundColor: colors.light, 
      color: colors.dark, 
      fontFamily: "'Playfair Display', serif",
      scrollBehavior: 'smooth'
    }}>
      {/* Hero Section */}
      <header style={{ 
        minHeight: '100vh', 
        display: 'flex', 
        flexDirection: 'column',
        justifyContent: 'center',
        alignItems: 'center',
        textAlign: 'center',
        padding: '20px',
        background: `linear-gradient(rgba(41, 28, 14, 0.7), rgba(41, 28, 14, 0.7)), url('https://images.unsplash.com/photo-1511795409834-ef04bbd61622?auto=format&fit=crop&q=80&w=2069')`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        color: colors.light
      }}>
        <h1 style={{ fontSize: '4rem', marginBottom: '10px', fontWeight: 'bold' }}>Константин Китаев</h1>
        <p style={{ fontSize: '1.5rem', fontStyle: 'italic', maxWidth: '600px', borderTop: `1px solid ${colors.taupe}`, paddingTop: '20px' }}>
          "Проведение торжества со вкусом веселья"
        </p>
        <div style={{ marginTop: '40px' }}>
          <a href="#contact" style={{ 
            padding: '15px 40px', 
            backgroundColor: colors.brown, 
            color: 'white', 
            textDecoration: 'none', 
            borderRadius: '50px',
            fontWeight: 'bold',
            transition: '0.3s'
          }}>Забронировать дату</a>
        </div>
      </header>

      {/* About Section */}
      <section style={{ padding: '100px 20px', maxWidth: '1000px', margin: '0 auto' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '50px', alignItems: 'center' }}>
          <div style={{ 
            backgroundColor: colors.taupe, 
            height: '500px', 
            borderRadius: '20px',
            backgroundImage: `url('https://images.unsplash.com/photo-1472653431158-6364773b2a56?auto=format&fit=crop&q=80&w=2069')`,
            backgroundSize: 'cover'
          }}></div>
          <div>
            <h2 style={{ color: colors.brown, fontSize: '2.5rem', marginBottom: '30px' }}>Душевный подход к каждому гостю</h2>
            <p style={{ lineHeight: '1.8', fontSize: '1.1rem' }}>
              Яркий представитель немногочисленного круга ведущих и утонченный организатор. 
              Моя главная сторона — это искренность. Я знаю, как воплотить Ваши пожелания в незабываемый праздник, 
              независимо от погоды за окном. Главное — дарить тепло!
            </p>
            <div style={{ marginTop: '30px', display: 'flex', gap: '20px' }}>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '2rem', fontWeight: 'bold', color: colors.brown }}>10+</span>
                <p>Лет опыта</p>
              </div>
              <div style={{ textAlign: 'center' }}>
                <span style={{ fontSize: '2rem', fontWeight: 'bold', color: colors.brown }}>500+</span>
                <p>Событий</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Services */}
      <section style={{ backgroundColor: colors.dark, color: colors.light, padding: '100px 20px' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <h2 style={{ textAlign: 'center', fontSize: '2.5rem', marginBottom: '60px' }}>Ваше идеальное событие</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '30px' }}>
            {services.map((service, index) => (
              <div key={index} style={{ 
                border: `1px solid ${colors.taupe}`, 
                padding: '40px', 
                textAlign: 'center',
                transition: '0.3s',
                cursor: 'default'
              }}>
                <h3 style={{ fontSize: '1.5rem' }}>{service}</h3>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* WOW Effects */}
      <section style={{ padding: '100px 20px', maxWidth: '1200px', margin: '0 auto' }}>
        <h2 style={{ textAlign: 'center', color: colors.brown, fontSize: '2.5rem', marginBottom: '60px' }}>WOW-эффекты в арсенале</h2>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '15px' }}>
          {wowEffects.map((effect, index) => (
            <div key={index} style={{ 
              backgroundColor: colors.beige, 
              padding: '15px 30px', 
              borderRadius: '10px',
              fontWeight: '500'
            }}>
              {effect}
            </div>
          ))}
        </div>
      </section>

      {/* Geography */}
      <section style={{ backgroundColor: colors.taupe, padding: '60px 20px', textAlign: 'center' }}>
        <h3 style={{ color: colors.dark }}>Работаю по всей России:</h3>
        <p style={{ fontSize: '1.2rem', marginTop: '10px' }}>
          Ульяновск • Казань • Самара • Набережные Челны • Буинск • Тетюши
        </p>
      </section>

      {/* Footer / Contact */}
      <footer id="contact" style={{ padding: '100px 20px', textAlign: 'center', backgroundColor: colors.light }}>
        <h2 style={{ fontSize: '2.5rem', color: colors.dark }}>Давайте создадим праздник вместе!</h2>
        <p style={{ margin: '20px 0', fontSize: '1.2rem' }}>Свяжитесь со мной любым удобным способом</p>
        <div style={{ display: 'flex', justifyContent: 'center', gap: '30px', marginTop: '40px' }}>
          <button style={{ padding: '15px 30px', backgroundColor: '#25D366', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer' }}>WhatsApp</button>
          <button style={{ padding: '15px 30px', backgroundColor: '#0088cc', color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer' }}>Telegram</button>
          <button style={{ padding: '15px 30px', backgroundColor: colors.dark, color: 'white', border: 'none', borderRadius: '5px', cursor: 'pointer' }}>Позвонить</button>
        </div>
        <p style={{ marginTop: '80px', opacity: '0.6' }}>© 2026 Константин Китаев. Все права защищены.</p>
      </footer>
    </div>
  );
};

export default PortfolioSite;
