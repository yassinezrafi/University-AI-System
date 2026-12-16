package heritage;

public class OrdinateurDeBureau extends Ordinateur {
    private String alimentation;

    public OrdinateurDeBureau(String nom, double prix, double resolutionEcran, String processeur, long ram,
                              SystemeExploitation systemeExploitation, long disqueDur, String carteGraphique,
                              String alimentation) {
        super(nom, prix, resolutionEcran, processeur, ram, systemeExploitation, disqueDur, carteGraphique);
        this.alimentation = alimentation;
    }

    @Override
    public int garantirAppareil() {
        return 1;
    }

    public String getAlimentation() {
        return alimentation;
    }

    public void setAlimentation(String alimentation) {
        this.alimentation = alimentation;
    }

    @Override
    public String toString() {
        return "OrdinateurDeBureau [alimentation=" + alimentation + ", getDisqueDur()=" + getDisqueDur()
                + ", garantirAppareil()=" + garantirAppareil() + ", getId()=" + getId() + ", getAlimentation()="
                + getAlimentation() + ", getResolutionEcran()=" + getResolutionEcran() + ", getNom()=" + getNom()
                + ", getCarteGraphique()=" + getCarteGraphique() + ", getReference()=" + getReference() + ", getPrix()="
                + getPrix() + ", getProcesseur()=" + getProcesseur() + ", toString()=" + super.toString()
                + ", getRam()=" + getRam() + ", getSystemeExploitation()=" + getSystemeExploitation() + "]";
    }

}