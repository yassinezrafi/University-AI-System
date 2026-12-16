package heritage;

public class OrdinateurPortable extends Ordinateur {
    private long capaciteBatterie;

    public OrdinateurPortable(String nom, double prix, double resolutionEcran, String processeur, long ram,
                              SystemeExploitation systemeExploitation, long disqueDur, String carteGraphique,
                              long capaciteBatterie) {
        super(nom, prix, resolutionEcran, processeur, ram, systemeExploitation, disqueDur, carteGraphique);
        this.capaciteBatterie = capaciteBatterie;
    }

    @Override
    public int garantirAppareil() {
        return 2;
    }

    public long getCapaciteBatterie() {
        return capaciteBatterie;
    }

    public void setCapaciteBatterie(long capaciteBatterie) {
        this.capaciteBatterie = capaciteBatterie;
    }

    @Override
    public String toString() {
        return "OrdinateurPortable [capaciteBatterie=" + capaciteBatterie + ", getDisqueDur()=" + getDisqueDur()
                + ", garantirAppareil()=" + garantirAppareil() + ", getId()=" + getId() + ", getCapaciteBatterie()="
                + getCapaciteBatterie() + ", getResolutionEcran()=" + getResolutionEcran() + ", getNom()=" + getNom()
                + ", getReference()=" + getReference() + ", getPrix()=" + getPrix() + ", getProcesseur()="
                + getProcesseur() + ", toString()=" +", getRam()=" + getRam()
                + ", getSystemeExploitation()=" + getSystemeExploitation() + "]";
    }


}