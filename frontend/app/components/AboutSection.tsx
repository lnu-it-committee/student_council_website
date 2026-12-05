import Link from 'next/link';

export default function AboutSection() {
    return (
        <section id="about" className="hero" aria-labelledby="about-title">
            <div className="hero-in" style={{ display: 'block', maxWidth: 820, paddingBlock: 80, textAlign: 'center' }}>
                <div className="hero-txt">
                    <span className="sticker">Про нас</span>
                    <h2 id="about-title">Студентська рада <em>ФПМІ</em></h2>
                    <p className="slogan" style={{ marginInline: 'auto' }}>
                        Ми допомагаємо студентам із навчальними питаннями, гуртожитком і стипендією,
                        організовуємо події та розвиваємо ІТ-проєкти факультету. Маєш ідею або хочеш
                        долучитися до студентського життя? Будемо раді тобі!
                    </p>
                    <div className="btns" style={{ justifyContent: 'center' }}>
                        <Link href="#contacts" className="btn f">Долучитись</Link>
                    </div>
                </div>
            </div>
        </section>
    );
}
