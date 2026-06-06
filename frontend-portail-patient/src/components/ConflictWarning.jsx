import { useEffect, useState } from 'react';
import { AlertTriangle, X, ArrowLeft, Calendar, Clock, Building2 } from 'lucide-react';
import api from '../services/api';

/**
 * ConflictWarning
 * Appelle GET /conflicts/check avant la confirmation d'un RDV.
 * Si conflit : affiche une alerte avec les détails du RDV existant.
 *
 * Props:
 *  - telephone: string
 *  - date: string (YYYY-MM-DD)
 *  - heure: string (HH:MM)
 *  - onConflict: (conflictData) => void
 *  - onNoConflict: () => void
 */
export default function ConflictWarning({ telephone, date, heure, onConflict, onNoConflict }) {
  const [loading, setLoading] = useState(false);
  const [conflict, setConflict] = useState(null);
  const [checked, setChecked] = useState(false);

  useEffect(() => {
    if (!telephone || !date || !heure) return;
    setChecked(false);
    setConflict(null);
    setLoading(true);

    api.get('/conflicts/check', {
      params: { telephone, date, heure },
    })
      .then(({ data }) => {
        setChecked(true);
        if (data.conflit) {
          setConflict(data);
          onConflict && onConflict(data);
        } else {
          onNoConflict && onNoConflict();
        }
      })
      .catch(() => {
        // En cas d'erreur réseau, on laisse passer (ne bloque pas)
        setChecked(true);
        onNoConflict && onNoConflict();
      })
      .finally(() => setLoading(false));
  }, [telephone, date, heure]);

  if (loading) {
    return (
      <div style={{
        display: 'flex', alignItems: 'center', gap: '0.75rem',
        padding: '1rem 1.25rem',
        background: '#f0f7ff',
        border: '1px solid #baddfd',
        borderRadius: 14,
        fontSize: '0.875rem', color: '#225688',
      }}>
        <div style={{
          width: 18, height: 18,
          border: '2px solid #baddfd',
          borderTopColor: '#026ec8',
          borderRadius: '50%',
          animation: 'spin 0.8s linear infinite',
          flexShrink: 0,
        }} />
        Vérification des disponibilités...
      </div>
    );
  }

  if (!checked || !conflict) return null;

  return (
    <div style={{
      background: '#fff7ed',
      border: '1.5px solid #fed7aa',
      borderRadius: 16,
      padding: '1.25rem 1.5rem',
      marginBottom: '1.25rem',
    }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.875rem' }}>
        <div style={{
          width: 40, height: 40, borderRadius: 12, flexShrink: 0,
          background: '#fef3c7', border: '1px solid #fde68a',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <AlertTriangle size={20} color="#d97706" />
        </div>
        <div style={{ flex: 1 }}>
          <p style={{ fontWeight: 700, color: '#92400e', fontSize: '0.9375rem', marginBottom: '0.375rem' }}>
            Conflit de rendez-vous détecté
          </p>
          <p style={{ color: '#b45309', fontSize: '0.8125rem', lineHeight: 1.6, marginBottom: '0.875rem' }}>
            Vous avez déjà un rendez-vous confirmé au même créneau horaire dans un autre cabinet.
          </p>

          <div style={{
            background: 'white',
            border: '1px solid #fed7aa',
            borderRadius: 12,
            padding: '0.875rem 1rem',
            display: 'flex', flexDirection: 'column', gap: '0.5rem',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8125rem', color: '#78350f' }}>
              <Building2 size={14} color="#d97706" />
              <strong>Cabinet :</strong> {conflict.cabinet_nom}
            </div>
            {conflict.medecin && (
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8125rem', color: '#78350f' }}>
                <X size={14} color="#d97706" />
                <strong>Médecin :</strong> {conflict.medecin}
              </div>
            )}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8125rem', color: '#78350f' }}>
              <Calendar size={14} color="#d97706" />
              <strong>Date :</strong> {date}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.8125rem', color: '#78350f' }}>
              <Clock size={14} color="#d97706" />
              <strong>Heure :</strong> {conflict.heure}
            </div>
          </div>

          <p style={{ color: '#b45309', fontSize: '0.75rem', marginTop: '0.75rem' }}>
            Veuillez choisir un autre créneau ou annuler votre rendez-vous existant avant de continuer.
          </p>
        </div>
      </div>
    </div>
  );
}
