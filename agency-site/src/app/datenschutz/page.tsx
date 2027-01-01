import type { Metadata } from "next";
import { LegalPage } from "@/components/legal-page";
import { agency } from "@/lib/content";

export const metadata: Metadata = {
  title: "Datenschutzerklärung",
  description: `Wie ${agency.name} Personendaten nach dem Schweizer Datenschutzgesetz (nDSG) bearbeitet.`,
  alternates: { canonical: "/datenschutz" },
};

// Template based on the revised Swiss Data Protection Act (DSG, in force since 1.9.2023).
// Fill the [..] fields and have it reviewed before going live.
export default function Datenschutz() {
  return (
    <LegalPage title="Datenschutzerklärung" updated={agency.privacyUpdated}>
      <p>
        Mit dieser Datenschutzerklärung informieren wir, welche Personendaten wir im Zusammenhang mit dieser Website
        und unseren Dienstleistungen bearbeiten, zu welchem Zweck und welche Rechte Sie haben. Massgebend ist das
        Schweizer Bundesgesetz über den Datenschutz (DSG) und die Datenschutzverordnung (DSV).
      </p>

      <h2>1. Verantwortliche Stelle</h2>
      <p>
        {agency.name}, {agency.owner}
        <br />
        {agency.street}, {agency.city}, {agency.country}
        <br />
        E-Mail: <a href={`mailto:${agency.email}`}>{agency.email}</a>
      </p>

      <h2>2. Besuch dieser Website</h2>
      <p>
        Beim Aufruf der Website speichert unser Hosting-Anbieter technisch notwendige Angaben in Server-Logfiles:
        IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Referrer sowie Browser und Betriebssystem. Diese Daten
        dienen dem sicheren und stabilen Betrieb und werden nach kurzer Zeit gelöscht. Hosting-Anbieter:
        [Hosting-Anbieter, Sitz/Land].
      </p>
      <p>
        Diese Website verwendet <strong>keine Tracking- oder Marketing-Cookies</strong> und keine Analyse-Tools.
        Die Schriften werden von unserem eigenen Server geladen; es findet dabei keine Verbindung zu Google statt.
      </p>

      <h2>3. Kontakt per E-Mail</h2>
      <p>
        Wenn Sie uns schreiben, bearbeiten wir Ihre Angaben (Name, E-Mail-Adresse, Inhalt der Nachricht), um Ihre
        Anfrage zu beantworten und allfällige Folgefragen zu klären.
      </p>

      <h2>4. Terminbuchung über Cal.com</h2>
      <p>
        Für die Buchung eines Erstgesprächs verlinken wir auf Cal.com (Cal.com, Inc., USA). Erst wenn Sie den Link
        öffnen, werden Daten an Cal.com übermittelt. Die Angaben, die Sie dort eintragen (z. B. Name, E-Mail,
        gewünschter Termin), verwenden wir zur Durchführung des Gesprächs. Für die Bearbeitung durch Cal.com gilt
        deren Datenschutzerklärung.
      </p>

      <h2>5. Offerten, Aufträge und Rechnungen</h2>
      <p>
        Für Offerten, Verträge und die Abwicklung von Aufträgen bearbeiten wir Kontakt- und Vertragsdaten unserer
        Kundinnen und Kunden. Geschäftsunterlagen bewahren wir gemäss den gesetzlichen Pflichten auf
        (in der Regel 10 Jahre, Art. 958f OR).
      </p>

      <h2>6. KI-Automatisierungen für Kundinnen und Kunden</h2>
      <p>
        Bearbeiten wir im Rahmen eines Auftrags Personendaten unserer Kundinnen und Kunden (z. B. bei einer
        E-Mail-Automatisierung), handeln wir als Auftragsbearbeiter nach Art. 9 DSG. Wir setzen dabei nur
        Dienste ein, die mit dem Kunden vereinbart wurden, und nur im vereinbarten Umfang.
      </p>

      <h2>7. Bekanntgabe ins Ausland</h2>
      <p>
        Einzelne Dienstleister (z. B. Hosting oder Terminbuchung) können Daten ausserhalb der Schweiz bearbeiten,
        etwa in der EU oder den USA. Erfolgt eine Bekanntgabe in einen Staat ohne angemessenen Datenschutz, stützen
        wir uns auf geeignete Garantien nach Art. 16 DSG, insbesondere die Standardvertragsklauseln der
        EU-Kommission in der von der Schweiz anerkannten Fassung oder – sofern der Anbieter zertifiziert ist – das
        Swiss-U.S. Data Privacy Framework.
      </p>

      <h2>8. Aufbewahrung und Sicherheit</h2>
      <p>
        Wir bearbeiten Personendaten nur so lange, wie es für den Zweck nötig ist oder gesetzliche Pflichten es
        verlangen. Wir schützen sie mit angemessenen technischen und organisatorischen Massnahmen, zum Beispiel
        verschlüsselter Übertragung (HTTPS) und beschränkten Zugriffsrechten.
      </p>

      <h2>9. Ihre Rechte</h2>
      <ul>
        <li>Auskunft über die zu Ihrer Person bearbeiteten Daten (Art. 25 DSG)</li>
        <li>Berichtigung unrichtiger Daten</li>
        <li>Löschung oder Einschränkung der Bearbeitung, soweit keine Aufbewahrungspflicht besteht</li>
        <li>Widerspruch gegen bestimmte Bearbeitungen</li>
        <li>Herausgabe oder Übertragung Ihrer Daten (Art. 28 DSG)</li>
      </ul>
      <p>
        Für Anfragen genügt eine E-Mail an <a href={`mailto:${agency.email}`}>{agency.email}</a>. Sie können sich
        zudem an den Eidgenössischen Datenschutz- und Öffentlichkeitsbeauftragten (EDÖB) wenden:{" "}
        <a href="https://www.edoeb.admin.ch" rel="noopener" target="_blank">www.edoeb.admin.ch</a>.
      </p>

      <h2>10. Änderungen</h2>
      <p>
        Wir können diese Datenschutzerklärung anpassen. Es gilt die auf dieser Seite veröffentlichte aktuelle
        Fassung.
      </p>
    </LegalPage>
  );
}
