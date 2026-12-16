import java.util.ArrayList;
import java.util.Scanner;
public class act1_3 {
    public static void main(String[] args) {
        ArrayList<Integer> ids = new ArrayList<Integer>();
        ArrayList<String> references = new ArrayList<String>();
        ArrayList<String> noms = new ArrayList<String>();
        ArrayList<Double> prix = new ArrayList<Double>();

        ids.add(0);
        references.add("Prelt50");
        noms.add("PC Portable Dell Vostro 3500");
        prix.add(1999.0);

        ids.add(1);
        references.add("ÉeB21");
        noms.add("Écouteur JBL T125BT");
        prix.add(129.0);

        ids.add(2);
        references.add("SpNo2");
        noms.add("Smartphone INFINIX Hot 10");
        prix.add(439.0);

        ids.add(3);
        references.add("Mu8a3");
        noms.add("Micro Casque 588 Filaire");
        prix.add(9.900);

        ids.add(4);
        references.add("SpA4");
        noms.add("Smartphone NOKIA C1");
        prix.add(185.0);
            for(int i = 0; i <= ids.size()-1; i++ ){
            System.out.print("ID "+  ids.get(i) + " ");
            System.out.print("references "+ references.get(i)+ " ");
            System.out.print("noms "+noms.get(i)+ " ");
            System.out.println("prix "+ prix.get(i)+ " ");}
         System.out.println("remove first lien ");
        ids.remove(0);
        references.remove(0);
        noms.remove(0);
        prix.remove(0);
            for(int i = 0; i <= ids.size()-1; i++ ){
            System.out.print("ID "+  ids.get(i) + " ");
            System.out.print("references "+ references.get(i)+ " ");
            System.out.print("noms "+noms.get(i)+ " ");
            System.out.println("prix "+ prix.get(i)+ " ");}
        System.out.println("size of ids");
        System.out.println(ids.size());

        System.out.println("get 1 from ids ");
        System.out.println(ids.get(1));
         System.out.println("set ids of index 1 to 55");
        ids.set(1,55);
            for(int i = 0; i <= ids.size()-1; i++ ){
            System.out.print("ID "+  ids.get(i) + " ");
            System.out.print("references "+ references.get(i)+ " ");
            System.out.print("noms "+noms.get(i)+ " ");
            System.out.println("prix "+ prix.get(i)+ " ");}

    }}