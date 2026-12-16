package heritage;

public abstract class AppareilInformatique extends Article implements Garantissable {
    private double resolutionEcran;
    private String processeur;
    private long ram;
    private SystemeExploitation systemeExploitation;

    public AppareilInformatique(int id, String nom, double prix, double resolutionEcran,
            String processeur, long ram, SystemeExploitation systemeExploitation) {
        super(id, nom, prix);
        this.resolutionEcran = resolutionEcran;
        this.processeur = processeur;
        this.ram = ram;
        this.systemeExploitation = systemeExploitation;
}

@Override
    public abstract int garantirAppareil();