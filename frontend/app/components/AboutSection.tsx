import Link from 'next/link';

export default function AboutSection() {
    return (
        <section id="about" className="hero" aria-labelledby="about-title">
            <div className="about-layout">
                <article className="about-card about-card-left">
                    <span className="tape" aria-hidden="true" />
                    <span className="about-card-icon" aria-hidden="true">✳</span>
                    <h3>Підтримка студентів</h3>
                    <p>Підкажемо з навчанням, гуртожитком.</p>
                </article>

                <div className="hero-txt about-copy">
                    <span className="sticker">Про нас</span>
                    <h2 id="about-title">Студентська рада <em>ФПМІ</em></h2>
                    <p className="slogan">
                        Ми допомагаємо студентам із навчальними питаннями, гуртожитком і стипендією,
                        організовуємо події та розвиваємо ІТ-проєкти факультету. Маєш ідею або хочеш
                        долучитися до студентського життя? Будемо раді тобі!
                    </p>
                    <div className="btns">
                        <Link href="#contacts" className="btn f">Долучитись</Link>
                    </div>
                </div>

                <article className="about-card about-card-right">
                    <span className="tape r" aria-hidden="true" />
                    <span className="about-card-icon" aria-hidden="true">⌘</span>
                    <h3>Ідеї та події</h3>
                    <p>Створюємо проєкти й події, що об’єднують факультет.</p>
                </article>
            </div>
        </section>
    );
}
