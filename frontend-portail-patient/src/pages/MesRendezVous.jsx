import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, Phone, Calendar, Clock, Building2, User, Trash2, AlertCircle, ArrowLeft, CheckCircle2 } from 'lucide-react';
import { patientsAPI, appointmentsAPI, getApiError } from '../services/api';

export default function MesRendezVous() {
  const [telephone, setTelephone] = useState('');
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const [appointments, setAppointments] = useState([]);
  const [error, setError] = useState(null);
  const [successMsg, setSuccessMsg] = useState(null);
  const [cancellingId, setCancellingId] = useState(null);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!telephone.trim()) return;

    setLoading(true);
    setError(null);
    setSuccessMsg(null);
    setSearched(true);

    try {
      const data = await patientsAPI.getMyRdv(telephone);
      setAppointments(data.rendez_vous || []);
    } catch (err) {
      setError(getApiError(err));
      setAppointments([]);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (cancelToken, rdvId) => {
    if (!window.confirm('Êtes-vous sûr de vouloir annuler ce rendez-vous ?')) {
      return;
    }

    setCancellingId(rdvId);
    setError(null);
    setSuccessMsg(null);

    try {
      await appointmentsAPI.cancel(cancelToken);
      setSuccessMsg('Votre rendez-vous a été annulé avec succès.');
      // Mettre à jour l'état local
      setAppointments((prev) =>
        prev.map((rdv) => (rdv.rdv_id === rdvId ? { ...rdv, statut: 'ANNULE' } : rdv))
      );
    } catch (err) {
      setError(getApiError(err));
    } finally {
      setCancellingId(null);
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'CONFIRME':
      case 'COMPLET':
        return (
          <span style={{
            padding: '0.25rem 0.75rem', borderRadius: 100, fontSize: '0.75rem', fontWeight: 600,
            background: '#e6f4ea', color: '#137333', border: '1px solid #ceead6'
          }}>
            Confirmé
          </span>
        );
      case 'ANNULE':
        return (
          <span style={{
            padding: '0.25rem 0.75rem', borderRadius: 100, fontSize: '0.75rem', fontWeight: 600,
            background: '#fce8e6', color: '#c5221f', border: '1px solid #fad2cf'
          }}>
            Annulé
          </span>
        );
      case 'EN_ATTENTE':
      default:
        return (
          <span style={{
            padding: '0.25rem 0.75rem', borderRadius: 100, fontSize: '0.75rem', fontWeight: 600,
            background: '#fef7e0', color: '#b06000', border: '1px solid #fde293'
          }}>
            En attente
          </span>
        );
    }
  };

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', fontFamily: "'Inter', sans-serif" }}>
      {/* Page Header */}
      <div style={{
        background: 'linear-gradient(135deg, #092C56 0%, #225688 100%)',
        borderRadius: 24,
        padding: '2.5rem 2rem',
        marginBottom: '2rem',
        position: 'relative',
        overflow: 'hidden',
      }}>
        <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none' }}>
          <div style={{
            position: 'absolute', top: '-20%', right: '-10%',
            width: 300, height: 300, borderRadius: '50%',
            background: 'radial-gradient(circle, rgba(169,203,224,0.15) 0%, transparent 70%)',
          }} />
        </div>
        <h1 style={{
          fontFamily: "'DM Sans', sans-serif",
          fontSize: 'clamp(1.5rem, 3.5vw, 2.25rem)',
          fontWeight: 700, color: 'white',
          marginBottom: '0.5rem', letterSpacing: '-0.02em',
        }}>
          Mes Rendez-vous
        </h1>
        <p style={{ color: 'rgba(169,203,224,0.85)', fontSize: '0.9375rem', maxWidth: 500, lineHeight: 1.5 }}>
          Consultez et gérez vos rendez-vous pris dans l'ensemble de nos cabinets médicaux en saisissant votre numéro de téléphone.
        </p>
      </div>

      {/* Notifications */}
      {error && (
        <div className="alert-error" style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <AlertCircle size={18} />
          {error}
        </div>
      )}
      {successMsg && (
        <div style={{
          background: '#e6f4ea', border: '1px solid #ceead6', color: '#137333',
          padding: '1rem 1.25rem', borderRadius: 14, marginBottom: '1.5rem',
          display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.9rem', fontWeight: 500
        }}>
          <CheckCircle2 size={18} />
          {successMsg}
        </div>
      )}

      {/* Search form */}
      <div style={{
        background: 'white', borderRadius: 20, padding: '1.75rem',
        border: '1px solid rgba(169,203,224,0.3)',
        boxShadow: '0 4px 24px rgba(9,44,86,0.06)',
        marginBottom: '2rem',
      }}>
        <form onSubmit={handleSearch} style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: 260, position: 'relative' }}>
            <div style={{
              position: 'absolute', left: '0.875rem', top: '50%', transform: 'translateY(-50%)',
              pointerEvents: 'none', display: 'flex', alignItems: 'center'
            }}>
              <Phone size={18} color="#A9CBE0" />
            </div>
            <input
              type="tel"
              placeholder="Saisissez votre numéro de téléphone (ex: 0612345678)"
              value={telephone}
              onChange={(e) => setTelephone(e.target.value)}
              required
              style={{
                width: '100%', padding: '0.875rem 1rem 0.875rem 2.75rem',
                borderRadius: 14, border: '1.5px solid #A9CBE0',
                fontSize: '0.9375rem', color: '#092C56', outline: 'none',
                fontFamily: "'Inter', sans-serif", transition: 'all 0.2s ease',
              }}
              onFocus={e => {
                e.target.style.borderColor = '#225688';
                e.target.style.boxShadow = '0 0 0 3px rgba(34,86,136,0.12)';
              }}
              onBlur={e => {
                e.target.style.borderColor = '#A9CBE0';
                e.target.style.boxShadow = 'none';
              }}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            style={{
              padding: '0.875rem 2rem',
              background: 'linear-gradient(135deg, #092C56, #225688)',
              color: 'white', border: 'none', borderRadius: 14,
              fontWeight: 600, fontSize: '0.9375rem', cursor: 'pointer',
              display: 'flex', alignItems: 'center', gap: '0.5rem',
              boxShadow: '0 4px 16px rgba(34,86,136,0.25)',
              transition: 'all 0.2s ease',
            }}
            onMouseEnter={e => { if(!loading) e.target.style.transform = 'translateY(-1px)'; }}
            onMouseLeave={e => { e.target.style.transform = 'none'; }}
          >
            {loading ? (
              <div style={{
                width: 18, height: 18, borderRadius: '50%',
                border: '2px solid rgba(255,255,255,0.4)', borderTopColor: 'white',
                animation: 'spin 0.8s linear infinite',
              }} />
            ) : (
              <Search size={18} />
            )}
            Rechercher
          </button>
        </form>
      </div>

      {/* Results */}
      {loading && (
        <div style={{ display: 'flex', justifyContent: 'center', padding: '3rem 0' }}>
          <div style={{
            width: 40, height: 40, borderRadius: '50%',
            border: '3px solid #A9CBE0', borderTopColor: '#225688',
            animation: 'spin 0.8s linear infinite',
          }} />
        </div>
      )}

      {!loading && searched && appointments.length === 0 && (
        <div style={{
          background: 'white', borderRadius: 20, padding: '3rem 2rem',
          textAlign: 'center', border: '1px dashed rgba(169,203,224,0.5)',
          color: '#668CA9',
        }}>
          <Calendar size={48} color="#A9CBE0" style={{ margin: '0 auto 1.25rem' }} />
          <h3 style={{ fontWeight: 700, color: '#092C56', marginBottom: '0.5rem' }}>Aucun rendez-vous trouvé</h3>
          <p style={{ fontSize: '0.875rem', maxWidth: 400, margin: '0 auto' }}>
            Nous n'avons trouvé aucun rendez-vous associé au numéro <strong>{telephone}</strong>.
          </p>
        </div>
      )}

      {!loading && appointments.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <h2 style={{ fontSize: '1.125rem', fontWeight: 700, color: '#092C56', marginBottom: '0.25rem' }}>
            Vos Rendez-vous ({appointments.length})
          </h2>
          {appointments.map((rdv) => (
            <div
              key={rdv.rdv_id}
              style={{
                background: 'white', borderRadius: 20, padding: '1.5rem',
                border: '1px solid rgba(169,203,224,0.3)',
                boxShadow: '0 4px 20px rgba(9,44,86,0.04)',
                display: 'flex', flexDirection: 'column', gap: '1.25rem',
                opacity: rdv.statut === 'ANNULE' ? 0.75 : 1,
                transition: 'opacity 0.2s ease',
              }}
            >
              {/* Header card info */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '0.75rem' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.375rem' }}>
                    <Building2 size={16} color="#225688" />
                    <span style={{ fontWeight: 700, color: '#092C56', fontSize: '1.0625rem' }}>
                      {rdv.cabinet.nom}
                    </span>
                  </div>
                  <div style={{ fontSize: '0.8125rem', color: '#668CA9', marginLeft: '1.5rem' }}>
                    {rdv.cabinet.adresse}
                  </div>
                </div>
                {getStatusBadge(rdv.statut)}
              </div>

              <hr style={{ border: '0', borderTop: '1px solid #F0F5F4', margin: '0' }} />

              {/* Body details */}
              <div style={{
                display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
                gap: '1rem',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <div style={{
                    width: 32, height: 32, borderRadius: 10, background: '#F0F5F4',
                    display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0
                  }}>
                    <User size={16} color="#225688" />
                  </div>
                  <div>
                    <div style={{ fontSize: '0.6875rem', color: '#668CA9', textTransform: 'uppercase', fontWeight: 600 }}>
                      Médecin
                    </div>
                    <div style={{ fontSize: '0.875rem', fontWeight: 600, color: '#092C56' }}>
                      {rdv.medecin.nom}
                    </div>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <div style={{
                    width: 32, height: 32, borderRadius: 10, background: '#F0F5F4',
                    display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0
                  }}>
                    <Calendar size={16} color="#225688" />
                  </div>
                  <div>
                    <div style={{ fontSize: '0.6875rem', color: '#668CA9', textTransform: 'uppercase', fontWeight: 600 }}>
                      Date & Heure
                    </div>
                    <div style={{ fontSize: '0.875rem', fontWeight: 600, color: '#092C56' }}>
                      {rdv.creneau.date} à {rdv.creneau.heure_debut}
                    </div>
                  </div>
                </div>
              </div>

              {rdv.motif && (
                <div style={{
                  background: '#F0F5F4', borderRadius: 12, padding: '0.75rem 1rem', fontSize: '0.8125rem',
                  color: '#668CA9', display: 'flex', gap: '0.5rem', flexDirection: 'column'
                }}>
                  <strong style={{ color: '#092C56', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
                    Motif de consultation
                  </strong>
                  <span>{rdv.motif}</span>
                </div>
              )}

              {/* Actions */}
              {rdv.statut !== 'ANNULE' && rdv.cancel_token && (
                <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '0.25rem' }}>
                  <button
                    onClick={() => handleCancel(rdv.cancel_token, rdv.rdv_id)}
                    disabled={cancellingId === rdv.rdv_id}
                    style={{
                      display: 'inline-flex', alignItems: 'center', gap: '0.5rem',
                      padding: '0.625rem 1.25rem', border: '1px solid #fecaca',
                      background: '#fff5f5', color: '#dc2626', borderRadius: 12,
                      fontSize: '0.8125rem', fontWeight: 600, cursor: 'pointer',
                      transition: 'all 0.2s ease',
                    }}
                    onMouseEnter={e => {
                      e.target.style.background = '#fef2f2';
                      e.target.style.borderColor = '#fca5a5';
                    }}
                    onMouseLeave={e => {
                      e.target.style.background = '#fff5f5';
                      e.target.style.borderColor = '#fecaca';
                    }}
                  >
                    {cancellingId === rdv.rdv_id ? (
                      <div style={{
                        width: 14, height: 14, borderRadius: '50%',
                        border: '2px solid rgba(220,38,38,0.4)', borderTopColor: '#dc2626',
                        animation: 'spin 0.8s linear infinite',
                      }} />
                    ) : (
                      <Trash2 size={14} />
                    )}
                    Annuler le rendez-vous
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Back button */}
      <div style={{ marginTop: '2.5rem', textAlign: 'center' }}>
        <Link
          to="/"
          style={{
            display: 'inline-flex', alignItems: 'center', gap: '0.5rem',
            color: '#225688', textDecoration: 'none', fontWeight: 600, fontSize: '0.875rem'
          }}
        >
          <ArrowLeft size={16} />
          Retour à l'accueil
        </Link>
      </div>

      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}
