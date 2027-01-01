import type { Metadata } from "next";
import { LegalPage } from "@/components/legal-page";
import { agency } from "@/lib/content";

export const metadata: Metadata = {
  title: "Impressum",
  description: `Impressum und Kontaktangaben von ${agency.name}.`,
  alternates: { canonical: "/impressum" },
};

export default function Impressum() {
  return (
    <LegalPage title="Impressum">
      <h2>Kontaktadresse</h2>
      <p>
        {agency.name}
        <br />
        {agency.owner}
        <br />
        {agency.street}
        <br />
        {agency.city}, {agency.country}
        <br />
        E-Mail: <a href={`mailto:${agency.email}`}>{agency.email}</a>
        {agency.phone && (
          <>
            <br />
            Telefon: {agency.phone}
          </>
        )}
      </p>
      {agency.uid && (
        <p>
          UID: {agency.uid}
          {agency.vatRegistered ? " MWST" : ""}
        </p>
      )}

      <h2>Haftungsausschluss</h2>
      <p>
        Wir prüfen die Inhalte dieser Website sorgfältig, übernehmen aber keine Gewähr für Richtigkeit,
        Vollständigkeit und Aktualität. Für Inhalte verlinkter externer Websites sind ausschliesslich deren
        Betreiber verantwortlich.
      </p>

      <h2>Urheberrechte</h2>
      <p>
        Texte, Gestaltung und Bilder dieser Website gehören {agency.name} oder den genannten Rechteinhabern.
        Eine Verwendung ist nur mit schriftlicher Zustimmung erlaubt.
      </p>
    </LegalPage>
  );
}
