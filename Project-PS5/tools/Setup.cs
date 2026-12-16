using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;
using System.Threading.Tasks;
using System.Text;
class Setup: Form {
 TextBox path=new TextBox {Left=25,Top=90,Width=435,Text=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"ProjectPS5-Installed")};
 Button pick=new Button{Text="…",Top=89,Left=470,Width=45};
 Button install=new Button{Text="安装",Top=191,Left=396,Width=120,Height=34};
 ProgressBar bar=new ProgressBar{Top=146,Left=25,Width=490};
 Setup(){
  Text="Project PS5    |    安装";Width=565;Height=285;StartPosition=FormStartPosition.CenterScreen;
  FormBorderStyle=FormBorderStyle.FixedDialog;MaximizeBox=false;
  Controls.AddRange(new Control[]{new Label{Text="独立 Windows 主机外壳    ·    需要本机 Vodka 环境\r\n选择新的空目录。安装程序只在该目录写入文件。",Left=25,Top=21,Height=60,Width=505},path,pick,install,bar});
  pick.Click+=(s,e)=>{using(var d=new FolderBrowserDialog())if(d.ShowDialog()==DialogResult.OK)path.Text=Path.Combine(d.SelectedPath,"ProjectPS5");};
  install.Click+=async(s,e)=>{
   try{
    var folder=Path.GetFullPath(path.Text);
    install.Enabled=pick.Enabled=path.Enabled=ControlBox=false;
    var progress=new Progress<int>(v=>bar.Value=v);
    await Task.Run(()=>Extract(folder,progress));
    MessageBox.Show("安装完成。请运行 "+Path.Combine(folder,"ProjectPS5.exe"));Close();
   }catch(Exception ex){MessageBox.Show(ex.Message);install.Enabled=pick.Enabled=path.Enabled=ControlBox=true;}
  };
 }
 static void Extract(string folder,IProgress<int> progress){
  if(Directory.Exists(folder)&&Directory.GetFileSystemEntries(folder).Length!=0)throw new IOException("目录非空。请选择新的安装目录。");
  Directory.CreateDirectory(folder);
  using(var resource=Assembly.GetExecutingAssembly().GetManifestResourceStream("Payload"))
  using(var zip=new ZipArchive(resource,ZipArchiveMode.Read)){
   long total=0,written=0;foreach(var file in zip.Entries)total+=file.Length;
   foreach(var file in zip.Entries){
    string dest=Path.GetFullPath(Path.Combine(folder,file.FullName));
    if(!dest.StartsWith(folder.TrimEnd('\\')+"\\",StringComparison.OrdinalIgnoreCase))throw new IOException("路径无效");
    Directory.CreateDirectory(Path.GetDirectoryName(dest));file.ExtractToFile(dest,false);written+=file.Length;
    if(progress!=null)progress.Report((int)(100*written/total));
   }
  }
 }
 [STAThread] static int Main(string[] args){
  if(args.Length==2&&args[0]=="--verify-install"){try{Extract(Path.GetFullPath(args[1]),null);return 0;}catch{return 1;}}
  Application.EnableVisualStyles();Application.Run(new Setup());return 0;
 }
}
